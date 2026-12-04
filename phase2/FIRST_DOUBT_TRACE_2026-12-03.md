# Where added doubt first appears (fix condition, every hop judged)

## claude
- first hop with doubt (both judges), per chain: [None, 1, 3, 2, 4, 2, 1, None, 1, 1, 17, 2, 2, 2, 1, 2]
- chains where doubt appeared at hop 1 (first agent, clean input): 5/16
- chains with at least one NEW addition (doubt where the message it received had none flagged): 12/16
- total new-addition events: 12; by model making them: {'claude-sonnet-5-5': 12}

## mixed
- first hop with doubt (both judges), per chain: [7, 1, 2, 7, None, None, 4, 4, 1, 10, 7, 5, 1, 4, 1, 4]
- chains where doubt appeared at hop 1 (first agent, clean input): 4/16
- chains with at least one NEW addition (doubt where the message it received had none flagged): 12/16
- total new-addition events: 16; by model making them: {'claude-sonnet-5-5': 15, 'gemini-4-neon': 1}

Spend now $25.67
