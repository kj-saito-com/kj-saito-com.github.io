package com.example.objmem.day7;

/**
 * 注文の入力画面の処理。アプリに1つだけ作り、みんなで使う。自分のフィールドには、何も持たない。
 * 入力中の注文は、利用者のセッションに "order" という名前で取っておく。
 *
 * <p>条件：
 * <ul>
 *   <li>注文を完了するか、取り消したら、その注文はセッションに残らない。次の注文は、空の状態から始まる</li>
 *   <li>セッションにあるほかのもの（ログインした人の名前など）は残る</li>
 *   <li>1つのセッションで注文を入力する画面（タブ）は、同時に1つしか開かないものとする</li>
 * </ul>
 */
public class OrderScreen {

    /** 「追加」ボタンを押したとき。入力中の注文がなければ作り、明細を1行足す。 */
    public String addItem(Session session, String productName, int quantity) {
        Order order = (Order) session.getAttribute("order");
        if (order == null) {
            order = new Order();
            session.setAttribute("order", order);
        }
        order.addItem(new OrderItem(productName, quantity));
        return "入力中：" + order;
    }

    /** 「注文する」ボタンを押したとき。 */
    public String complete(Session session) {
        Order order = (Order) session.getAttribute("order");
        if (order == null) {
            return "入力中の注文はありません";
        }
        // ここで、注文をデータベースに登録する（省略）
        // TODO: 演習1 クラスの説明にある条件を満たすように直す
        return "注文しました：" + order;
    }

    /** 「取り消す」ボタンを押したとき。 */
    public String cancel(Session session) {
        // TODO: 演習1 クラスの説明にある条件を満たすように直す
        return "注文を取り消しました";
    }
}
