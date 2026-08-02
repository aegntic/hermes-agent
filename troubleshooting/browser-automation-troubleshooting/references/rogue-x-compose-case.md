# Case: Rogue x.com/compose/post Tabs

## Symptoms

User reports Chrome constantly opening new `x.com` tabs. Initial assumption: a Hermes cron job. Actual cause: ad-hoc `post_tweet_v*.py` experiments.

## What Was Found

`ps aux` showed:

```
/opt/google/chrome/chrome --remote-debugging-port=9222 \
  --user-data-dir=/tmp/chrome-tweet \
  --window-size=1280,900 \
  https://x.com/compose/post
```

A child bash process revealed a Python script being written on-the-fly and executed:

```
python3 /home/ae/post_tweet_v8.py
```

Disk search found a family of scripts:

```
/home/ae/post_tweet.py
/home/ae/post_tweet_v2.py ... /home/ae/post_tweet_v9.py
/home/ae/tmp/post_tweet.py
```

## Diagnosis Steps Used

1. `ps aux --sort=-%cpu | grep -E 'chrome|x.com|twitter|xurl|xitter' | head -50`
2. `crontab -l`
3. `systemctl --user list-timers --all`
4. `systemctl --user list-units --type=service --state=running`
5. `ls /home/ae/post_tweet*.py`
6. `ps aux | grep -iE 'post_tweet|x.com/compose'`

## Resolution

1. Kill the Chrome process by URL/profile pattern, not all Chrome:

   ```bash
   pkill -f 'chrome.*x.com/compose/post'
   pkill -f 'chrome.*chrome-tweet'
   ```

2. Remove the ad-hoc scripts:

   ```bash
   rm -f /home/ae/post_tweet.py /home/ae/post_tweet_v*.py /home/ae/tmp/post_tweet.py
   ```

## Lesson

Experimental browser-automation scripts can outlive their intended one-shot use and keep relaunching Chrome via remote debugging. They are not always managed by cron or systemd. Check `ps` for command-line URLs and temp profiles before searching schedules.
