# greyhat wrapper install (2026-07-07)

Repo: https://github.com/d34db33f-1007/grayhat
Problem: README claims `pip3 install -r requirements.txt` but raw.githubusercontent.com returns 404 for requirements.txt
Real deps: only `requests` and `strongtyping`
Solution: shallow clone + uv venv + direct uv pip install of the two packages + PYTHONPATH hack + import test
Success output: "ok"

Command that worked:
rm -rf /tmp/grayhat /tmp/greyhat && git clone --depth 1 https://github.com/d34db33f-1007/grayhat.git /tmp/grayhat && uv venv /tmp/greyhat && uv pip install --python /tmp/greyhat/bin/python requests strongtyping && PYTHONPATH=/tmp/grayhat /tmp/greyhat/bin/python -c "from grayhat import Build, s3; print('ok')"
