@activity.defn
async def download_pdf(url: str, raw_dir: str) -> DownloadResult:
    raw = Path(raw_dir)
    family, dest = _dest_for(url, raw)          # dest = slug + sha1(url)[:8].pdf  (stable per url)
    if dest.exists():                            # idempotent resume: already have it
        data = dest.read_bytes()
        return DownloadResult(url, "exists", family, dest.relative_to(raw).as_posix(),
                              len(data), sha256_bytes(data))
    resp = requests.get(url, headers={"User-Agent": crawler_mod.USER_AGENT},
                        timeout=60, allow_redirects=True)
    resp.raise_for_status()                      # raise → Temporal retries transient failures
    data = resp.content
    if not data.startswith(b"%PDF"):
        return DownloadResult(url, "not_pdf")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return DownloadResult(url, "ok", family, dest.relative_to(raw).as_posix(),
                          len(data), sha256_bytes(data))