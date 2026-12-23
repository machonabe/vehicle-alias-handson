# Databricks notebook source
# MAGIC %md
# MAGIC # 03b_ex3_pages_api：Page を API で作る・更新する（講師用・任意）
# MAGIC
# MAGIC `pages/` の 3 つの Page（車両・同一機種判定ルール・採算KPIの定義）を、Pages の REST API で**下書き**として作ります。2 回目以降は、同じ Page の本文を更新します。
# MAGIC
# MAGIC - 講師が Exercise 3 の前に Page を用意するときや、画面での作成が間に合わなかった参加者の代わりに Page を作るときに使います。
# MAGIC - Page の名前・Synonyms・本文は、`pages/*.md` と同じものです（下のセルに埋め込み済み）。本文の `workspace.vehicle_alias_handson` は、`00_config` のカタログ・スキーマに置き換えます。
# MAGIC - 本番では、Page をこのようにコードで管理し、対応テーブルの承認と同じ流れで更新すると、Page とテーブルの食い違いを防げます。
# MAGIC
# MAGIC > **💡 解説**
# MAGIC > - **なぜ**：Page を画面で 1 つずつ作ると、車種が増えたときに手間がかかり、内容もそろいません。API で作れば、同じ定義を何度でも同じ形で登録できます。
# MAGIC > - **仕組み**：`POST /api/2.0/knowledge/pages` で Page を作り、`PATCH /api/2.0/knowledge/pages/<id>?update_mask=...` で更新します。API の操作には、画面と同じ権限が必要です。作った Page の ID は、テーブル `handson_pages` に記録します。
# MAGIC > - **注意**：下書きの Page は、作った本人の Genie One の会話でだけ使われます。`PUBLISH = True` にすると公開され、アカウント内でその Domain を閲覧できる全員の Genie One で使われます。公開するのは講師だけにします。

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

# MAGIC %md
# MAGIC ### 設定（必要に応じて変更）
# MAGIC
# MAGIC - `DOMAIN_NAME`：Page を置く Domain の名前。見つからない場合は、既定の Domain「General」に置きます。
# MAGIC - `STAGE`：`session1` は Exercise 3 の内容（車両・同一機種判定ルールの 2 つ）、`session2` は第2回の内容（「第2回で本文に追記する節」を加え、「採算KPIの定義」も作る）です。
# MAGIC - `PUBLISH`：`True` にすると公開します（講師のみ設定）。

# COMMAND ----------

DOMAIN_NAME = "Vehicle Profitability"
STAGE = _param("page_stage") or "session1"      # session1 / session2
PUBLISH = (_param("page_publish") or "false").lower() == "true"
assert STAGE in ("session1", "session2"), STAGE
print(f"Domain: {DOMAIN_NAME} / STAGE: {STAGE} / PUBLISH: {PUBLISH}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Page の原稿を読み込み、送る内容を作る
# MAGIC
# MAGIC > **💡 解説**
# MAGIC > - **仕組み**：`pages/*.md` の「登録フィールド」の表から名前・Description・Synonyms を、「本文（…）」の見出しの下から本文を取り出します。本文は Markdown のまま送ると、見出し・表・箇条書きとして表示されます。
# MAGIC > - **利点**：GitHub の原稿と Databricks の Page が同じ内容になります。原稿を直してこのノートブックを実行し直せば、Page も同じ内容に更新されます。

# COMMAND ----------

import json
import re

# pages/*.md（tools/build_notebooks.py が埋め込む）
PAGE_SOURCES = json.loads(r"""__PAGES_JSON__""")
TARGETS = ["01_model_alpha_11th_gen.md", "02_same_vehicle_rules.md"]
if STAGE == "session2":
    TARGETS.append("03_profitability_kpi_definitions.md")


def field(md, label):
    m = re.search(rf"^\| {re.escape(label)} \| (.+?) \|$", md, re.M)
    if not m:
        raise ValueError(f"登録フィールドに「{label}」がありません")
    return m.group(1).strip()


def page_request(md):
    body = re.split(r"^## 本文（.*）\n", md, maxsplit=1, flags=re.M)[1]
    main, _, extra = body.partition("\n---\n\n## 第2回で本文に追記する節")
    main = main.strip()
    if STAGE == "session2" and extra:
        sections = re.split(r"^(?=### )", extra, flags=re.M)[1:]
        main += "\n\n" + "\n".join(s.strip() + "\n" for s in sections)
    return {
        "display_name": field(md, "Page名").strip("`"),
        "description": field(md, "Description"),
        "synonyms": [s.strip().strip("`") for s in field(md, "Synonyms").split(" / ")],
        "body": main.replace("workspace.vehicle_alias_handson", FQ_SCHEMA).strip(),
    }


requests_ = {name: page_request(PAGE_SOURCES[name]) for name in TARGETS}
for name, req in requests_.items():
    print(f"{name}: {req['display_name']}（Synonyms {len(req['synonyms'])} 件、本文 {len(req['body'])} 字）")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Domain を探し、Page を作る（すでにあれば更新する）
# MAGIC
# MAGIC > **💡 解説**
# MAGIC > - **仕組み**：`GET /api/2.0/domains` で Domain の一覧を読み、名前（表示名かタグ名）が一致するものを使います。前回作った Page の ID を `handson_pages` で確認し、あれば `PATCH` で更新し、なければ（または削除されていれば）`POST` で作ります。
# MAGIC > - **利点**：何度実行しても、Page が増えずに最新の内容にそろいます。

# COMMAND ----------

from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

domains, token = [], None
while True:
    resp = w.api_client.do("GET", "/api/2.0/domains", query={"page_token": token} if token else None)
    domains += resp.get("domains", [])
    token = resp.get("next_page_token")
    if not token:
        break
domain = next((d for d in domains if DOMAIN_NAME in (d.get("display_name"), d.get("tag_key"))), None)
if domain is None:
    domain = next(d for d in domains if d.get("tag_key") == "system.general_domain")
    print(f"⚠️ Domain「{DOMAIN_NAME}」が見つからないので、General に作ります")
print("Domain:", domain.get("display_name") or domain.get("tag_key"), domain["name"])

run_sql("CREATE TABLE IF NOT EXISTS handson_pages (source_file STRING, page_name STRING, display_name STRING, updated_at TIMESTAMP)")
known = {r.source_file: r.page_name for r in spark.table(f"{CATALOG}.{SCHEMA}.handson_pages").collect()}

host = w.config.host.rstrip("/")
state = "PUBLISHED" if PUBLISH else "DRAFT"
results = []
for name, req in requests_.items():
    page = None
    if name in known:
        try:
            page = w.api_client.do("PATCH", f"/api/2.0/knowledge/{known[name]}",
                                   query={"update_mask": "display_name,description,synonyms,body,state"},
                                   body={**req, "state": state})
            action = "更新"
        except Exception as e:
            print(f"（{name} の前回の Page は使えないので作り直します：{str(e).splitlines()[0][:120]}）")
    if page is None:
        page = w.api_client.do("POST", "/api/2.0/knowledge/pages",
                               body={**req, "domain": domain["name"], "state": state})
        action = "作成"
    results.append((name, page["name"], req["display_name"]))
    print(f"✅ {action}（{page.get('state')}）: {req['display_name']} → {host}/discover/pages/{page['name'].split('/')[-1]}")

spark.createDataFrame([(n, p, d) for n, p, d in results], "source_file STRING, page_name STRING, display_name STRING") \
    .createOrReplaceTempView("_new_pages")
run_sql("""
MERGE INTO handson_pages t USING _new_pages s ON t.source_file = s.source_file
WHEN MATCHED THEN UPDATE SET page_name = s.page_name, display_name = s.display_name, updated_at = current_timestamp()
WHEN NOT MATCHED THEN INSERT (source_file, page_name, display_name, updated_at)
  VALUES (s.source_file, s.page_name, s.display_name, current_timestamp())
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ### 後片付け（ハンズオンの後）
# MAGIC
# MAGIC 下のセルの `CONFIRM_DELETE` を `True` にして実行すると、このノートブックで作った Page を削除します。画面で作った Page は削除しません。
# MAGIC
# MAGIC > **💡 解説**
# MAGIC > - **仕組み**：`handson_pages` に記録した ID の Page だけを `DELETE /api/2.0/knowledge/pages/<id>` で削除します。`99_cleanup` でスキーマを削除すると記録も消えるので、先にこのセルを実行します。

# COMMAND ----------

CONFIRM_DELETE = False  # ← 削除する Page を確認してから True にして実行

for r in spark.table(f"{CATALOG}.{SCHEMA}.handson_pages").collect():
    if CONFIRM_DELETE:
        try:
            w.api_client.do("DELETE", f"/api/2.0/knowledge/{r.page_name}")
            print("🗑️ 削除しました:", r.display_name, r.page_name)
        except Exception as e:
            print("（削除済みか、権限がありません）", r.display_name, str(e).splitlines()[0][:120])
    else:
        print("削除対象:", r.display_name, r.page_name, "（CONFIRM_DELETE = True にすると削除します）")
if CONFIRM_DELETE:
    run_sql("DELETE FROM handson_pages")
