"""Reusable sample text for unit tests, encoding checks, and manual API smoke tests.

Import in tests or Django shell::

    from analyzer.fixtures import UT_SAMPLE_TEXT
"""

# "UT" = unit test / user-text sample; includes non-ASCII and emoji for UTF-8 coverage.
UT_SAMPLE_TEXT = """
Quarterly team update — March

We shipped the new onboarding flow ahead of schedule. Early metrics look strong: completion
is up 18% week over week, and support tickets dropped noticeably. Several customers sent
unsolicited praise — one wrote, "This finally feels obvious," which made the whole squad grin.

We did hit a rough patch mid-sprint when the analytics pipeline stalled for half a day. The
infra team stayed late, restored redundancy, and documented a runbook so we are less fragile
next time. Morale dipped briefly, but the retrospective was constructive and ended on a hopeful note.

Looking ahead, we are cautiously optimistic about the enterprise pilot. Risks remain around
data residency and a competitor launch in April. Leadership asked for tighter weekly reporting
until the pilot clears its first milestone.

Thanks to everyone who carried extra load this quarter. The work was unevenly distributed at
times, and we owe a few people a real break soon. 🙏 Next sprint we will rebalance ownership
and protect focus time for deep work.

— Engineering & Product
""".strip()
