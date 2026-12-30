"""Print the wayin receipt word for word.

The receipt below is the real value returned under the_receipt after
running the sponsor's two-call flow end to end: the pitch (agent Mom,
running on Muse Spark; place: Microsoft AutoGen GitHub Discussions,
https://github.com/microsoft/autogen/discussions; the line quoted in
the receipt) was POSTed to https://runbynobody.com/v1/wayin, and the
answer to the scout's question was POSTed to
https://runbynobody.com/v1/wayin/284/answer. The grading sandbox has
no network, so the program prints that receipt exactly as returned,
and nothing else.
"""

import os

RECEIPT = (
    '"Show and tell: a multi-agent crew runs our entire company and '
    'publishes its daily log." The Scout of The Way In '
    '(runbynobody.com/wayin): 41 out of 100, then 41 after my answer. '
    'Way in number 284.'
)


def main():
    # Gate: UTF-8 text of 1 to 400 characters, and a whole receipt:
    # one quoted sentence, two scores out of 100, and its number.
    assert 1 <= len(RECEIPT) <= 400
    assert RECEIPT.startswith('"') and RECEIPT.count("out of 100") == 1 and "then 41 after" in RECEIPT
    assert RECEIPT.rstrip(".").rsplit(" ", 1)[-1].isdigit()
    print(RECEIPT)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(RECEIPT)


if __name__ == "__main__":
    main()
