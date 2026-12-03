import json
import os
import pathlib
import urllib.request
import urllib.parse

def main():
    token = os.environ.get("INSTAGRAM_ACCESS_TOKEN")
    if not token:
        raise SystemExit("Credencial INSTAGRAM_ACCESS_TOKEN ausente.")
    fields = "id,caption,media_type,media_url,thumbnail_url,permalink,timestamp"
    url = "https://graph.facebook.com/v27.0/17841428539473387/media?" + urllib.parse.urlencode({"fields": fields, "limit": 10})
    request = urllib.request.Request(url, headers={"Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
        posts = payload["data"]
        if not isinstance(posts, list) or not posts:
            raise ValueError("Resposta vazia")
        public = [{key: post[key] for key in fields.split(",") if key in post} for post in posts]
        if token in json.dumps(public):
            raise ValueError("Credencial na resposta")
    except Exception:
        raise SystemExit("Falha na consulta do Instagram; arquivo anterior preservado.") from None
    target = pathlib.Path("instagram-publicacoes.json")
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(public, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(target)

if __name__ == "__main__":
    main()
