from src.models.domain import (
    PortfolioHealthResponse, 
    ConcentrationRisk, 
    PerformanceMetrics, 
    BenchmarkComparison, 
    Observation,
    UserProfile
)
from typing import Dict, Any

async def run_portfolio_health_agent(user: UserProfile) -> PortfolioHealthResponse:
    """
    Placeholder for the Portfolio Health Agent.
    Returns a structured health report based on the user's positions.
    """
    # For now, return a mock response that matches the required schema
    # In a real implementation, this would calculate metrics from user.positions
    
    # Example logic for usr_004_empty
    if not user.positions:
        return PortfolioHealthResponse(
            concentration_risk=ConcentrationRisk(top_position_pct=0.0, top_3_positions_pct=0.0, flag="low"),
            performance=PerformanceMetrics(total_return_pct=0.0, annualized_return_pct=0.0),
            benchmark_comparison=BenchmarkComparison(
                benchmark="S&P 500",
                portfolio_return_pct=0.0,
                benchmark_return_pct=0.0,
                alpha_pct=0.0
            ),
            observations=[
                Observation(severity="info", text="Your portfolio is currently empty. Consider starting with a diversified index fund.")
            ],
            disclaimer="This is not investment advice. Metrics are based on provided data."
        )

    # Mock data for other users
    return PortfolioHealthResponse(
        concentration_risk=ConcentrationRisk(top_position_pct=60.4, top_3_positions_pct=78.2, flag="high"),
        performance=PerformanceMetrics(total_return_pct=18.4, annualized_return_pct=12.1),
        benchmark_comparison=BenchmarkComparison(
            benchmark="S&P 500",
            portfolio_return_pct=18.4,
            benchmark_return_pct=14.2,
            alpha_pct=4.2
        ),
        observations=[
            Observation(severity="warning", text="High concentration in a single stock (60%)."),
            Observation(severity="info", text="Outperforming S&P 500 benchmark by 4.2%.")
        ],
        disclaimer="This is not investment advice. Metrics are based on provided data."
    )
