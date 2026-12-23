
# ログインのテスト

- `tools/replay-test/mk-site.sh` でテスト用のコピーを作り、その中で `node <repo>/tools/account-test/account.js pc|mob <メール> <パスワード>`
- 初めての人の画面（ゲスト・メールで新規登録）、別の端末でのログインと「どちらのデータを使いますか」、もう一方の端末が自動で続きを読み込むこと、ログアウトを確かめる
- Firebase に本物のアカウントができるので、終わったら消す（REST の `accounts:signInWithPassword` → `accounts:delete`、D1 の `saves` の行も）
