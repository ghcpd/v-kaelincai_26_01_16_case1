import logging
import sys

sys.path.insert(0, "src")

from fake_useragent import UserAgent
from fake_useragent.log import logger


logging.basicConfig(level=logging.INFO)
logger.setLevel(logging.WARNING)


def show_sample(label: str, agent: UserAgent) -> None:
    print(f"{label}: {agent.random[:100]}...")


def main() -> None:
    print("=" * 70)
    print("fake-useragent Issue #440 - fixed version demo")
    print("=" * 70)

    scenarios = [
        ("Default", UserAgent()),
        ("Browser filter (chrome)", UserAgent(browsers=["chrome"])),
        ("Platform alias (pc)", UserAgent(platforms=["pc"])),
        (
            "Combined filter (chrome + pc)",
            UserAgent(browsers=["chrome"], platforms=["pc"]),
        ),
    ]

    for label, agent in scenarios:
        show_sample(label, agent)

    print("\nNo fallback warnings should appear above.")


if __name__ == "__main__":
    main()
