import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Allocation:
    maximum: int
    clones: int
    per_clone: int
    owner: int
    formation: int


def units(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("нужно целое число") from error
    if not 0 <= number <= 1_000_000_000:
        raise argparse.ArgumentTypeError("допустимо от 0 до 1000000000")
    return number


def allocate(chakra: int, reserve: int, cost: int, minimum: int, requested: int | None) -> Allocation:
    available = chakra - reserve
    maximum = available // (cost + minimum)
    clones = maximum if requested is None else requested
    if clones > maximum:
        required = reserve + clones * (cost + minimum)
        raise ValueError(f"не хватает {required - chakra} ед. чакры, максимум — {maximum} клонов")
    if clones == 0:
        return Allocation(maximum, 0, 0, chakra, 0)

    formation = clones * cost
    share, remainder = divmod(available - formation, clones)
    return Allocation(maximum, clones, share, reserve + remainder, formation)


def main() -> int:
    parser = argparse.ArgumentParser(description="Наруто — расчёт чакры для теневых клонов.")
    parser.add_argument("chakra", type=units, help="доступная чакра")
    parser.add_argument("--reserve", type=units, default=20, help="сколько оставить ниндзя")
    parser.add_argument("--cost", type=units, default=2, help="затраты на создание одного клона")
    parser.add_argument("--min-per-clone", type=units, default=10, help="минимум чакры для клона")
    parser.add_argument("--clones", type=units, help="сколько клонов создать, по умолчанию максимум")
    args = parser.parse_args()

    if args.reserve > args.chakra or args.min_per_clone == 0:
        parser.error("резерв не должен превышать запас, минимум на клона должен быть больше нуля")
    try:
        report = allocate(args.chakra, args.reserve, args.cost, args.min_per_clone, args.clones)
    except ValueError as error:
        parser.error(str(error))

    print(f"Предельное число клонов — {report.maximum}.")
    print(f"Выбранное число клонов — {report.clones}.")
    print(f"Чакра на одного клона — {report.per_clone}.")
    print(f"Чакра у ниндзя — {report.owner}. На создание потрачено — {report.formation}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
