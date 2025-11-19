# Claude Code Statusline

A custom statusline for Claude Code that displays essential information about your development environment.

## Features

- **Model**: Shows the abbreviated Claude model being used (e.g., S4.5 for Sonnet 4.5)
- **Git Branch**: Displays the current git branch when in a repository
- **Context Usage**: Shows the percentage of context tokens used (includes autocompact buffer)
- **Session Time**: Displays elapsed time in the format `⏱ mm:ss` or `⏱ hh:mm:ss`
- **Cost**: Shows the total cost of the session in USD

## Installation

1. Copy `settings.json` and `statusline.py` to your Claude Code configuration directory:
   ```bash
   cp settings.json ~/.claude/
   cp statusline.py ~/.claude/
   chmod +x ~/.claude/statusline.py
   ```

2. The statusline will automatically activate with Claude Code

## Configuration

The statusline is configured via `settings.json`:

```json
{
  "statusLine": {
    "type": "command",
    "command": "/home/pedro/.claude/statusline.py"
  },
  "alwaysThinkingEnabled": true,
  "model": "haiku"
}
```

Update the `command` path to match your installation location.

## Customization

To customize the statusline:

1. Edit `statusline.py` to modify the output format or add new information
2. The script reads JSON from stdin containing:
   - Model information (display name and ID)
   - Current working directory and git branch
   - Transcript path for token usage calculation
   - Session duration and cost

## Example Output

```
H4.5   —   git:main   —   ctx 45.2%   —   ⏱ 12:34   —   $0.15
```

## Requirements

- Python 3.7+
- Git (for branch detection)
- Claude Code

## License

MIT
