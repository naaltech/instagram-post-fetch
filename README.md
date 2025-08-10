# Instagram to Supabase Multi-Account Uploader

Fetches posts from 27 Instagram accounts and uploads them to Supabase database. Images are uploaded to ibb.co and stored as links.

## Features

- Automatically scans 27 Instagram accounts
- Fetches 20 posts per account
- Uploads images to ibb.co
- Duplicate post detection
- Rate limiting protection
- Supports carousel posts

## Setup

### 1. Install Dependencies
```bash
pip install instagrapi supabase-py requests pillow
```

### 2. Create Instagram Session
```bash
python session_creator.py
```

### 3. Configure API Keys
Create `config.py`:
```python
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_KEY = "your-anon-key-here"
IBB_API_KEY = "your-ibb-api-key-here"
```

### 4. Create Supabase Table
```sql
CREATE TABLE public.posts_instagram (
  id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
  created_at timestamp with time zone NOT NULL DEFAULT now(),
  name text,
  user_name text,
  time timestamp with time zone,
  description text,
  image_links json DEFAULT '{"links":[]}'::json,
  post_link text,
  CONSTRAINT posts_instagram_pkey PRIMARY KEY (id)
);
```

## Usage

```bash
python main.py
```

The script will:
1. Check each account
2. Skip private accounts
3. Fetch 20 posts per account
4. Skip existing posts
5. Upload images to ibb.co
6. Save to Supabase

## Troubleshooting

- **Session Error**: Run `python session_creator.py`
- **Supabase Error**: Check your config.py credentials
- **Instagram API Error**: Restart script or refresh session
