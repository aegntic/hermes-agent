# OpenCLI Command Reference (from `opencli list`)

Captured from live `opencli list` output on 2026-07-27. Run `opencli list` to get current.

## Facebook (cookie auth)
- `add-friend` — Send friend request
- `events` — Browse event categories
- `feed` — Get news feed
- `friends` — Friend suggestions
- `groups` — List your groups
- `join-group` — Join a group
- `login` — Open login page, wait for auth
- `marketplace-inbox` — Marketplace conversations
- `marketplace-listings` — Your seller listings
- `memories` — On This Day
- `notifications` — Recent notifications (unread/time/url/type)
- `profile` — User/page profile info
- `search` — Search people/pages/posts
- `whoami` — Current logged-in account

## Instagram (cookie auth)
- `collection-create` — Create saved-posts collection
- `collection-delete` — Delete collection
- `comment` — Comment on post
- `download` — Download images/videos from posts/reels
- `explore` — Explore/discover trending
- `follow` — Follow user
- `followers` — List followers
- `following` — List following
- `like` — Like post
- `login` — Open login, wait for auth
- `note` — Publish text note (UI)
- `post` — Post feed image/carousel (UI)
- `profile` — User profile info
- `reel` — Post reel video (UI)
- `save` — Save/bookmark post
- `saved` — Get saved posts (optional collection filter)
- `search` — Search users
- `story` — Post story image/video (UI)
- `unfollow` — Unfollow user
- `unlike` — Unlike post
- `unsave` — Unsave post
- `user` — Recent posts from user
- `whoami` — Current logged-in account

## Reddit (cookie auth)
- `comment` — Post comment
- `frontpage` — /r/all
- `home` — Personalized home (Best, requires login)
- `hot` — Hot posts
- `login` — Open login, wait for auth
- `popular` — /r/popular
- `read` — Read post + comments
- `reply` — Reply to comment
- `save` — Save/unsave post
- `saved` — Browse saved posts
- `search` — Search posts
- `subreddit` — Posts from subreddit
- `subreddit-info` — Subreddit metadata
- `subscribe` — Subscribe/unsubscribe
- `subscribed` — List subscribed subreddits
- `upvote` — Upvote/downvote
- `upvoted` — Browse upvoted posts
- `user` — User profile
- `user-comments` — User comment history
- `user-posts` — User submitted posts
- `whoami` — Current logged-in user

## Twitter/X (cookie auth)
- `article` — Fetch long-form article as Markdown
- `block` — Block user (UI)
- `bookmark-folder` — Read tweets in a bookmark folder
- `bookmark-folders` — List bookmark folders
- `bookmarks` — Fetch bookmarks (newest first)
- `download` — Download media (images/videos) from user or single tweet
- `follow` — Follow user (UI)
- `follow-batch` — Follow multiple users (UI)
- `followers` — Get followers (UI)
- `following` — Get following (cookie)
- `likes` — Liked tweets (cookie)
- `list-add` — Add user to owned list (UI)
- `list-add-batch` — Batch add to list (UI)
- `list-create` — Create list (cookie)
- `list-delete` — Delete owned list (UI)
- `list-remove` — Remove user from list (UI)
- `list-remove-batch` — Batch remove from list (UI)
- `list-tweets` — List timeline tweets (cookie)
- `lists` — Owned + subscribed lists (cookie)
- `login` — Open login, wait for auth
- `notifications` — Notifications feed (intercept)
- `profile` — User profile (cookie)
- `search` — Search tweets (with --from/--has/--exclude/--product filters)
- `trending` — Trending topics (cookie)
- `tweets` — User's recent tweets chronological (cookie)
- `unblock` — Unblock user (UI)
- `unfollow` — Unfollow user (UI)
- `whoami` — Current account (cookie)

## Xiaohongshu / 小红书 (cookie auth)
- `login` — Open login, wait for auth
- `user` — Public notes from user profile
- `whoami` — Current account

## Xueqiu / 雪球 (cookie auth)
- `login` — Open login, wait for auth
- `whoami` — Current account

## Weibo / 微博 (cookie auth)
- `comments` — Post comments
- `delete` — Delete own post
- `feed` — Timeline (for-you/following)
- `login` — Open login, wait for auth
- `me` — My profile
- `post` — Single post
- `publish` — Publish new post (UI)
- `user` — User profile
- `user-posts` — User posts with date filter
- `whoami` — Current account

## Bilibili / B站 (cookie auth)
- `hot` — Hot ranking
- `search` — Search
- `video` — Video details
- `user` — User profile

## LinkedIn (cookie auth)
- `inbox` — Messaging inbox
- `salesnav-inbox` — Sales Navigator inbox (UI)
- `salesnav-thread` — Sales Navigator thread (UI)

## Other Built-ins
- `hackernews top` — HN top stories
- `bilibili hot` — B站热门
- `v2ex` — V2EX (hot/latest/nodes/topics)
- `weibo` — Weibo commands
- `xiaohongshu` — 小红书 commands
- `xueqiu` — 雪球 commands
- `linux-do` — linux.do 社区
- `openalex` — Academic papers
- `tdx` — TikTok notifications
- `suno` — Generate music
- `wx` — WeChat local data (auto-install)

## Output Formats
`-f yaml` (default) | `-f json` | `-f csv` | `-f table`

## Profile Management
```bash
opencli profile list
opencli profile rename <contextId> <alias>
opencli profile use <alias>
opencli --profile <alias> <command>
```