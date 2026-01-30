import gurobipy as gp
from gurobipy import GRB


def solve_uc_formulation_2(params, lambda_s=10, alpha=0.0, p_RE=None):
    """
    Solves the Unit Commitment Problem using Formulation 2
    (explicit startup and shutdown variables).

    Parameters
    ----------
    params : dict
        Dictionary containing all model parameters.
    lambda_s : float
        Penalty parameter for excess generation.
    alpha : float
        Proportion of renewable energy considered.
    p_RE : dict
        Renewable energy production per time period.
    Returns
    -------
    model : gurobipy.Model
        Solved Gurobi model.
    """

    T, I = params["T"], params["I"]

    model = gp.Model("UC_Formulation_2")

    # =========================
    # Decision variables
    # =========================
    u = model.addVars(range(1, T+1), range(1, I+1), vtype=GRB.BINARY, name="u")
    v = model.addVars(range(1, T+1), range(1, I+1), vtype=GRB.BINARY, name="v")
    w = model.addVars(range(1, T+1), range(1, I+1), vtype=GRB.BINARY, name="w")
    p = model.addVars(range(1, T+1), range(1, I+1), lb=0, name="p")
    s = model.addVars(range(1, T+1), lb=0, name="s")

    # =========================
    # Objective function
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
    # Minimum uptime
    # =========================
    model.addConstrs(
        gp.quicksum(v[j, i] for j in range(t - params["L"][i] + 1, t + 1) if j >= 1)
        <= u[t, i]
        for i in range(1, I+1)
        for t in range(params["L"][i] + 1, T+1)
    )

    # =========================
    # Minimum downtime
    # =========================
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
    # Demand balance
    # =========================
    for t in range(1, T+1):
        renewable = alpha * p_RE[t] if p_RE is not None else 0
        model.addConstr(
            s[t] == gp.quicksum(p[t, i] for i in range(1, I+1))
                    + renewable
                    - params["d"][t]
        )

    model.addConstrs(s[t] >= 0 for t in range(1, T+1))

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
