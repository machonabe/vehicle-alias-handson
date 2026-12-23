# Page の登録内容：Model Alpha 11th Gen

> Pages は Unity Ontology（2026-12-17 に Genie Ontology から改名）の機能で、2026-11-11 に一般提供（GA）になりました。画面の項目名・配置は変わることがあります。
> このPageには機密原価・個人情報・規制対象データを書きません。Page はアカウント全体で使う機能で、内容がほかのリージョンに複製されることがあります。金額は Page に書かず、権限を付けた View（`v_vehicle_monthly_profitability`）から取得します。

## 登録フィールド

※ カタログ・スキーマ名は Free Edition の既定値（`workspace.vehicle_alias_handson`）です。`config/00_config` で変更した場合は、自分のカタログ・スキーマ名に読み替えてください。

| 項目 | 入力値 |
|---|---|
| Domain | `Vehicle Profitability` |
| Page名 | `Model Alpha 11th Gen` |
| Description | 国・部門・システムによって異なる名称とコードを持つ同一車両系列の正式な業務定義 |
| Synonyms | `Alpha` / `阿尔法` / `Project A11` / `Alpha 11M` / `JP-A11` / `CN-X123` / `DEV-A11` / `MTO-987` |
| Related assets | Exercise 3 で追加：<br>`workspace.vehicle_alias_handson.vehicle_alias_master`<br>`workspace.vehicle_alias_handson.canonical_vehicle`<br>`workspace.vehicle_alias_handson.development_plan`<br>`workspace.vehicle_alias_handson.sales_actual`<br>`workspace.vehicle_alias_handson.production_actual`<br>`workspace.vehicle_alias_handson.v_vehicle_monthly_profitability`<br>`workspace.vehicle_alias_handson.v_unresolved_records`<br>Exercise 5 の後に追加：<br>`workspace.vehicle_alias_handson.v_alias_review_queue`<br>Exercise 5B の後に追加（講師）：<br>`workspace.vehicle_alias_handson.v_evidence_score` |
| Sources | 「Alpha系列 車両名称・コード対応 仕様管理資料 SPEC-A11-ALIAS-001 Rev.3（架空）」<br>「Alpha系列 名称対応表 v3.xlsx（架空・中国営業企画）」<br>`workspace.vehicle_alias_handson.vehicle_alias_master`（確定マスタ） |

Synonyms に `CN-X123B` を入れていないのは意図的です。中国の旧販売システムのコードで、2025-05-31 に適用が終了しています。本文の対応表に記載し、適用期間で区別します。

Related assets には、その時点で作成済みのテーブル・View だけを追加できます。`v_alias_review_queue` は Exercise 5、`v_evidence_score` は Exercise 5B で作るので、それぞれの後に追加します。

---

## 本文（Exercise 3 で、以下をそのまま Page の本文に貼り付ける）

### 概要

**Model Alpha 11th Gen** は、Alpha 系列の第11世代にあたる車両の共通業務定義です。販売（日本・中国）、開発、生産では、この車両がそれぞれ別の名称とコードで管理されています。このPageでは、それらが **同じ車両（共通機種ID `VEHICLE-001`）** を指すことを定義します。

- 共通機種ID：**VEHICLE-001**
- グローバル名称：**Model Alpha 11th Gen**
- 車両系列 / 世代：Alpha / 第11世代
- 対象パワートレイン：ガソリン（GAS）、ハイブリッド（HEV）
- 含まないもの：派生EV「Alpha e」（`VEHICLE-003`）、先代「Model Alpha 10th Gen」（`VEHICLE-002`）

### 各国・部門の名称とコードの対応表

| 国 | 業務領域 | 名称 | コード | 適用開始 | 適用終了 | 状態 |
|---|---|---|---|---|---|---|
| 日本 | 販売 | Alpha | JP-A11 | 2024-04-01 | （無期限） | 確定 |
| 中国 | 販売 | 阿尔法 | CN-X123 | 2025-06-01 | （無期限） | 確定 |
| 中国 | 販売（旧システム） | 阿尔法 | CN-X123B | 2024-07-01 | 2025-05-31 | 確定（過去の承認履歴から取込） |
| グローバル | 開発計画 | Project A11 | DEV-A11 | 2022-01-01 | （無期限） | 確定 |
| 日本 | 生産管理（MTO） | Alpha 11M | MTO-987 | 2024-02-01 | （無期限） | 確定 |
| 日本 | 販売 | Alpha 特別仕様車 | JP-A11-SE | 2025-09-01 | （無期限） | 候補 → 人の承認後に確定 |

- 確定した対応は **`vehicle_alias_master` テーブル**で管理します。このPageの表は説明用です。両者が食い違う場合は、`vehicle_alias_master` の `approval_status = 'APPROVED'` の行を正とし、食い違いをマスタ管理担当に報告してください。
- 候補（`approval_status = 'CANDIDATE'`）の行は、人が承認するまで集計に含めません。

### 同一機種と判断する条件

次をすべて満たす場合に、Model Alpha 11th Gen（VEHICLE-001）と判断します。詳細は Page「同一機種判定ルール」を参照してください。

1. コード（表記揺れを正規化したもの）が、上の対応表の確定コードと一致する。
2. 対象データの業務領域（販売・開発・生産）が、そのコードの業務領域と一致する。
3. 対象データの年月が、そのコードの適用期間内にある。
4. 一致する共通機種IDが1つだけである。

### 同一機種と判断してはいけない条件

- **名称だけが一致する場合。**「Alpha」は先代（Model Alpha 10th Gen、コード JP-A10）でも使われています。
- **コードが似ているだけの場合**。例：`CN-X12` は `CN-X123`（Alpha）と `CN-X128`（Model Beta 3rd Gen）の両方に似ています。人が確認するまでは未確定です。
- **適用期間外の場合**。例：2025-06 以降の `CN-X123B`。
- **1つのコードが複数の共通機種IDに確定登録されている場合**。例：`MTO-990`。マスタの矛盾として扱い、集計から除外します。
- **AIの類似度スコアしか根拠がない場合**。スコアが高くても、人が承認するまでは候補です。
- **確定した対応がない表記の場合**。例：繁体字の「阿爾法」。簡体字の「阿尔法」と字形が似ていても、正規化ではそろえません。人が確認して `vehicle_alias_master` に登録するまでは、同一機種と判断しません。

### 世代・販売期間・パワートレインが異なる場合の扱い

| ケース | 扱い | 例 |
|---|---|---|
| 世代が異なる | **別の共通機種ID** | Alpha 10th Gen（JP-A10、MTO-950）は VEHICLE-002 |
| 同一世代で、販売期間中のコード変更（システム移行など） | **同じ共通機種ID**。適用期間で旧コードと新コードを切り替える | CN-X123B（〜2025-05）→ CN-X123（2025-06〜） |
| 同一世代で、パワートレインやドアが異なる（GAS / HEV、5D） | **同じ共通機種ID**。パワートレインは販売データの属性列（`powertrain`）で区別する | JP-A11 の GAS と HEV |
| 同一世代でも、別の開発プロジェクト・開発コードを持つ派生車 | **別の共通機種ID** | Alpha e（JP-A11E、DEV-A11E、MTO-995）は VEHICLE-003 |
| 特別仕様車・追加グレード | 原則として同じ共通機種ID。ただし新コードは候補として登録し、人が承認してから確定する | JP-A11-SE |

### 集計・分析するときのルール

- 計画・販売・生産を横断して集計するときは **`v_vehicle_monthly_profitability`** を使います。粒度は「共通機種ID × 月」です。
- 元テーブル（`sales_actual`、`production_actual`、`development_plan`）をコードで直接結合しないでください。コード体系が異なるため、結合できないか、誤って結合されます。
- 集計から除外されたデータ（未解決・マスタ矛盾）は **`v_unresolved_records`**（行ごとの一覧）と **`v_alias_review_queue`**（コードごとの確認待ちの一覧）で確認できます。回答するときは、除外されたデータがあることにも触れてください。
- 金額の単位は百万円、台数の単位は台です（ハンズオン用の架空データです）。

### 管理

- 定義のオーナー：Vehicle Profitability ドメイン マスタ管理担当（架空）
- 変更手順：`vehicle_alias_master` を更新して承認記録を残してから、このPageの対応表を更新する
- 最終レビュー日：2025-09-30（架空）

---

## 第2回で本文に追記する節（Exercise 5B の後に講師が追記する）

Exercise 3 では貼り付けません。Exercise 5B で根拠を集めた後に、公開中の Page に、本文の最後の節として追記します。

### 未確定の情報（確認中）

以下は**確定していない**情報です。回答するときは「可能性がある」「未承認」と明示し、集計には含めないでください。根拠の一覧は `alias_evidence`、スコアは `v_evidence_score` で確認できます。

| コード | 可能性のある車両 | 状態 | 根拠の概要 |
|---|---|---|---|
| TH-Z999（タイ販売） | Model Alpha 11th Gen（VEHICLE-001） | 要確認（根拠スコア 88点・未承認） | 出荷実績（MTO-987 をタイに TH-Z999 として出荷）、過去の原価シート、タイ営業企画のメモ、分析クエリでの併用 |
| KR-Q777（韓国販売） | Model Alpha 11th Gen（VEHICLE-001） | 未解決（根拠スコア 40点） | 原価シートと、生産管理へのヒアリングのみ。出荷記録の確認が必要 |

これらのコードは Synonyms に入れていません。人が承認して `vehicle_alias_master` で APPROVED になった後で、Synonyms と対応表に移します。
