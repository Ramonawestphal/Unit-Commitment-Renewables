import gurobipy as gp
from gurobipy import GRB


def solve_uc_formulation_1(params, lambda_s=10, alpha=0.0, p_RE=None):
    """
    Solves the Unit Commitment Problem using Formulation 1
    (logical constraints for minimum up- and downtime).

    This formulation uses a startup indicator variable z
    and enforces up/down times via future-time logical constraints.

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

    model = gp.Model("UC_Formulation_1")

    # =========================
    # Decision variables
    # =========================
    u = model.addVars(range(1, T+1), range(1, I+1),
                      vtype=GRB.BINARY, name="u")

    z = model.addVars(range(1, T+1), range(1, I+1),
                      vtype=GRB.BINARY, name="z")

    p = model.addVars(range(1, T+1), range(1, I+1),
                      lb=0, name="p")

    s = model.addVars(range(1, T+1),
                      lb=0, name="s")

    # =========================
    # Objective function
    # =========================
    model.setObjective(
        gp.quicksum(
            params["c_SU"][i] * z[t, i]
            + params["c_NL"][i] * u[t, i]
            + params["c_var"][i] * p[t, i]
            for t in range(1, T+1)
            for i in range(1, I+1)
        )
        + lambda_s * gp.quicksum(s[t] for t in range(1, T+1)),
        GRB.MINIMIZE
    )

    # =========================
    # Startup logic
    # =========================
    model.addConstrs(
        z[t, i] >= u[t, i] - u[t-1, i]
        for t in range(2, T+1)
        for i in range(1, I+1)
    )

    # =========================
    # Logical minimum uptime
    # =========================
    for i in range(1, I+1):
        for t in range(2, T+1):
            for tau in range(t + 1, min(t + params["L"][i] - 1, T) + 1):
                model.addConstr(
                    u[t, i] - u[t-1, i] <= u[tau, i],
                    name=f"min_uptime_{t}_{i}_{tau}"
                )

    # =========================
    # Logical minimum downtime
    # =========================
    for i in range(1, I+1):
        for t in range(2, T+1):
            for tau in range(t + 1, min(t + params["l"][i] - 1, T) + 1):
                model.addConstr(
                    u[t-1, i] - u[t, i] <= 1 - u[tau, i],
                    name=f"min_downtime_{t}_{i}_{tau}"
                )

    # =========================
    # Capacity constraints
    # =========================
    model.addConstrs(
        params["q"][i] * u[t, i] <= p[t, i]
        for t in range(1, T+1)
        for i in range(1, I+1)
    )

    model.addConstrs(
        p[t, i] <= params["Q"][i] * u[t, i]
        for t in range(1, T+1)
        for i in range(1, I+1)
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
            model.addConstr(z[1, i] == u[1, i])

    model.optimize()
    return model
