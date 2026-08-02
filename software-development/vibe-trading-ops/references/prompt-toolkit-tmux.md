# Controlling prompt_toolkit TUIs via tmux

Applies to: `vibe-trading chat`, Hermes interactive CLI, other PromptSession apps.

## Working pattern

```bash
tmux new-session -d -s app -x 120 -y 40 'your-tui-command'
# wait until capture shows prompt
tmux send-keys -t app -l '/help'   # -l = literal, no key-name expansion
tmux send-keys -t app Enter
sleep 1
tmux capture-pane -t app -p
```

## Broken patterns

| Action | Symptom |
|--------|---------|
| `tmux paste-buffer` | Text appears; Enter never submits |
| `printf 'cmd\r' > $(pane_tty)` | Often only types; submit ignored |
| `send-keys 'text' Enter` without `-l` when text has spaces/specials | Partial key expansion |
| Hermes `terminal(pty=true)` alone | Works for control, but no "workspace split pane" for the user |

## Why Enter fails after paste

Many apps bind plain Enter to "submit if buffer balanced, else newline" (vibe-trading: `agent/cli/input.py`). Bracketed paste leaves the session in a state where Enter inserts rather than accepts.

## Visible pane for the human

Hermes `--tui` has no split. Attach a real terminal:

```bash
setsid -f tilix --new-process -t 'App CLI' -e "tmux attach -t app"
```

Keep driving via send-keys/capture on the same session name.
