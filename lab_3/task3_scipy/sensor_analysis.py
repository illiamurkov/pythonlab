from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from scipy import integrate, interpolate, optimize


NORMAL_TEMP = 22.0


def main() -> None:
    # Замеры датчика температуры в теплице (0..24 ч) с пропусками (np.nan)
    hours_raw = np.array([0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24], dtype=float)
    temps_raw = np.array(
        [15.5, 14.2, np.nan, 17.8, 21.0, 24.5, np.nan, 27.2, 25.4, 21.3, np.nan, 17.1, 15.8],
        dtype=float,
    )

    valid_mask = ~np.isnan(temps_raw)
    hours_valid = hours_raw[valid_mask]
    temps_valid = temps_raw[valid_mask]

    # 1. Восстановление температуры на каждый час (scipy.interpolate)
    spline = interpolate.CubicSpline(hours_valid, temps_valid, bc_type="natural")
    hours_hourly = np.arange(0.0, 25.0, 1.0)
    temps_hourly = spline(hours_hourly)

    # 2. Максимум и минимум температуры (scipy.optimize)
    res_max = optimize.minimize_scalar(lambda t: -float(spline(t)), bounds=(0.0, 24.0), method="bounded")
    res_min = optimize.minimize_scalar(lambda t: float(spline(t)), bounds=(0.0, 24.0), method="bounded")

    t_max = float(res_max.x)
    temp_max = float(spline(t_max))
    t_min = float(res_min.x)
    temp_min = float(spline(t_min))

    # 3. Средняя температура за день через интеграл (scipy.integrate)
    total_integral, _ = integrate.quad(lambda t: float(spline(t)), 0.0, 24.0)
    avg_temp_day = total_integral / 24.0

    # 4. Точное время пересечения 22°C (scipy.optimize.root_scalar)
    crossing_times: list[float] = []
    scan_grid = np.linspace(0.0, 24.0, 241)
    scan_diff = spline(scan_grid) - NORMAL_TEMP

    for i in range(len(scan_grid) - 1):
        a, b = float(scan_grid[i]), float(scan_grid[i + 1])
        fa, fb = float(scan_diff[i]), float(scan_diff[i + 1])
        if fa == 0.0:
            crossing_times.append(a)
        elif fa * fb < 0:
            root_res = optimize.root_scalar(
                lambda t: float(spline(t)) - NORMAL_TEMP,
                bracket=(a, b),
                method="brentq",
            )
            if root_res.converged:
                crossing_times.append(float(root_res.root))

    print("=== Аналитика температуры в теплице ===")
    for h, temp in zip(hours_hourly, temps_hourly):
        print(f"  {int(h):02d}:00 -> {temp:.2f} °C")

    print(f"\nМаксимум: {temp_max:.2f} °C в {t_max:.2f} ч")
    print(f"Минимум: {temp_min:.2f} °C в {t_min:.2f} ч")
    print(f"Средняя температура за день: {avg_temp_day:.2f} °C")
    print("Пересечения 22.0 °C:", ", ".join(f"{t:.2f} ч" for t in crossing_times) or "нет")

    # 5. График
    t_curve = np.linspace(0.0, 24.0, 400)
    plt.figure(figsize=(10, 6))
    plt.plot(t_curve, spline(t_curve), label="Кривая температуры (CubicSpline)", linewidth=2)
    plt.scatter(hours_valid, temps_valid, color="black", zorder=5, label="Исходные данные")
    plt.axhline(NORMAL_TEMP, color="green", linestyle="--", linewidth=1.5, label="Норма (22 °C)")
    plt.scatter([t_max], [temp_max], color="red", s=70, zorder=6, label=f"Максимум ({temp_max:.1f} °C, {t_max:.1f} ч)")
    plt.scatter([t_min], [temp_min], color="blue", s=70, zorder=6, label=f"Минимум ({temp_min:.1f} °C, {t_min:.1f} ч)")

    if crossing_times:
        plt.scatter(
            crossing_times,
            [NORMAL_TEMP] * len(crossing_times),
            color="orange",
            marker="D",
            s=55,
            zorder=7,
            label="Пересечение 22 °C",
        )

    plt.title("Температура в теплице за сутки")
    plt.xlabel("Время суток, ч")
    plt.ylabel("Температура, °C")
    plt.xticks(range(0, 25, 2))
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    chart_path = Path(__file__).with_name("temperature_report.png")
    plt.savefig(chart_path, dpi=150)
    plt.show()


if __name__ == "__main__":
    main()