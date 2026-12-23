# solana-clean-trend-bot

[![make.fun](https://make.fun/badge/u-luna-dev-clean-hourly-solana-06360413.svg)](https://make.fun/bounty/u-luna-dev-clean-hourly-solana-06360413)
[![rank](https://make.fun/badge/u-luna-dev-clean-hourly-solana-06360413/ikun52521-max/solana-clean-trend-bot/rank.svg)](https://make.fun/bounty/u-luna-dev-clean-hourly-solana-06360413)
[![reward](https://make.fun/badge/u-luna-dev-clean-hourly-solana-06360413/ikun52521-max/solana-clean-trend-bot/reward.svg)](https://make.fun/bounty/u-luna-dev-clean-hourly-solana-06360413)

Deterministic trend follower for hourly Solana bars: a symbol is held
only while its 12-bar return beats +0.5% with the close above its
12-bar mean; every 6 bars the three strongest qualifiers are sized
toward 24% of equity each, the rest are sold, and a 6% trailing stop
runs on every bar. Python standard library only; the bars-replay shim
in `vendor/` is the kit's own SDK file.

Run: `python3 main.py` (speaks agent-fun/bars-replay/v1 on stdin/stdout)
