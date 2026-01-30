import gurobipy as gp
from gurobipy import GRB


def solve_uc_robust(
    params,
    r_hat,
    alpha=1.0,
    gamma=0.8,
    lambda_s=10
):
    """
    Solves a robust Unit Commitment Problem under worst-case
    renewable generation uncertainty.

    Renewable output is assumed to be at least:
        gamma * alpha * r_hat[t]

    Parameters
    ----------
    params : dict
        Standard UC parameters (from data_loader.extract_parameters)
    r_hat : dict
        Forecast renewable generation {t: value}
    alpha : float
        Renewable penetration parameter
    gamma : float
        Worst-case fraction of renewable forecast
    lambda_s : float
        Penalty parameter for surplus generation

    Returns
    -------
    model : gurobipy.Model
        Solved robust UC model
    """

    T, I = params["T"], params["I"]

    model = gp.Model("UC_Robust")

    # =========================
    # Decision variables
    # =========================
    u = model.addVars(range(1, T+1), range(1, I+1),
                      vtype=GRB.BINARY, name="u")
    v = model.addVars(range(1, T+1), range(1, I+1),
                      vtype=GRB.BINARY, name="v")
    w = model.addVars(range(1, T+1), range(1, I+1),
                      vtype=GRB.BINARY, name="w")
    p = model.addVars(range(1, T+1), range(1, I+1),
                      lb=0, name="p")
    s = model.addVars(range(1, T+1),
                      lb=0, name="s")

    # =========================
    # Objective
    # =========================
    model.setObjective(
        gp.quicksum(
            params["c_SU"][i] * v[t, i]
            + params["c_NL"][i] * u[t, i]
            + params["c_var"][i] * p[t, i]
            for t in range(1, T+1)
            for i in range(1, I+1)
        )
        + lambda_s * gp.quicksum(s[t] for t in range(1, T+1)),
        GRB.MINIMIZE
    )

    # =========================
    # Startup / shutdown logic
    # =========================
    model.addConstrs(
        v[t, i] >= u[t, i] - u[t-1, i]
        for t in range(2, T+1)
        for i in range(1, I+1)
    )

    model.addConstrs(
        v[t, i] <= u[t, i]
        for t in range(1, T+1)
        for i in range(1, I+1)
    )

    model.addConstrs(
        w[t, i] == v[t, i] + u[t-1, i] - u[t, i]
        for t in range(2, T+1)
        for i in range(1, I+1)
    )

    # =========================
    # Minimum up / down time
    # =========================
    model.addConstrs(
        gp.quicksum(v[j, i] for j in range(t - params["L"][i] + 1, t + 1) if j >= 1)
        <= u[t, i]
        for i in range(1, I+1)
        for t in range(params["L"][i] + 1, T+1)
    )

    model.addConstrs(
        gp.quicksum(w[j, i] for j in range(t - params["l"][i] + 1, t + 1) if j >= 1)
        <= 1 - u[t, i]
        for i in range(1, I+1)
        for t in range(params["l"][i] + 1, T+1)
    )

    # =========================
    # Capacity constraints
    # =========================
    model.addConstrs(
        params["q"][i] * u[t, i] <= p[t, i]
        for i in range(1, I+1)
        for t in range(1, T+1)
    )

    model.addConstrs(
        p[t, i] <= params["Q"][i] * u[t, i]
        for i in range(1, I+1)
        for t in range(1, T+1)
    )

    # =========================
    # Robust demand balance
    # =========================
    for t in range(1, T+1):
        worst_case_RE = gamma * alpha * r_hat[t]
        model.addConstr(
            s[t]
            == gp.quicksum(p[t, i] for i in range(1, I+1))
            + worst_case_RE
            - params["d"][t],
            name=f"robust_balance_{t}"
        )
        model.addConstr(s[t] >= 0)

    # =========================
    # Initial conditions
    # =========================
    for i in range(1, I+1):

        model.addConstr(
            gp.quicksum(u[t, i] for t in range(1, min(params["L"][i] + 1, T + 1)))
            >= params["L"][i] * u[1, i]
        )

        if params["U_1"][i] > 0:
            model.addConstr(
                gp.quicksum(
                    u[t, i]
                    for t in range(
                        1,
                        min(max(1, params["L"][i] - params["U_1"][i] + 1), T + 1)
                    )
                )
                >= params["L"][i] - params["U_1"][i]
            )

        if params["l"][i] - params["U_0"][i] > 0 and params["U_0"][i] > 0:
            model.addConstr(
                gp.quicksum(
                    u[t, i]
                    for t in range(
                        1,
                        min(max(1, params["l"][i] - params["U_0"][i] + 1), T + 1)
                    )
                )
                == 0
            )

        if params["U_0"][i] > 0 and params["l"][i] - params["U_0"][i] <= 0:
            model.addConstr(v[1, i] == u[1, i])

    model.optimize()
    return model
