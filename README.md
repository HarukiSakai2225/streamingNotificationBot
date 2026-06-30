# streamingNotificationBot

## Discord Bot

Kickという配信プラットフォームで、特定の配信者が配信を開始した際にDiscordサーバーへ通知するBotを制作しました。

### API連携

Kick APIを利用して配信状態を取得し、対象の配信者が配信を開始した場合にDiscordサーバーへ通知する処理を実装しました。

### OAuth認証

Kick APIを利用するために、OAuthによる認証処理を実装しました。

具体的には、localhost上に認可コードを受け取るためのローカルサーバーを立て、HTTPリクエストを通じて認証処理を行いました。その後、取得した認可コードを用いてAPI呼び出し用のaccess tokenと、更新用のrefresh tokenを取得しました。

### Token Refresh

access tokenには有効期限があるため、Bot本体でrefresh tokenを用いてaccess tokenを自動更新する処理を実装しました。

### Secret Management

refresh tokenなどの秘密情報はソースコードに直接書かず、JSON形式の設定ファイルとして分離し、Git管理対象から除外しました。
