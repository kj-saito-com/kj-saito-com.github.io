package com.example.objmem.day7;

/**
 * 演習1：注文を編集して、画面を閉じる（このファイルは変更しない）。
 * 実行する前に、予想を notes/day7.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        OrderCache cache = OrderCache.getInstance();

        EditScreen screen = new EditScreen(loadOrder());
        screen.open();
        System.out.println("開いたとき　　　：" + cache.show("A001"));

        // 数量を変える。まだ保存していない
        screen.changeQuantity(0, 5);
        System.out.println("数量を変えたあと：" + cache.show("A001"));

        // 編集を終えて画面を閉じる。画面は、もう使わない
        System.out.println(screen.close());
        screen = null;
        System.out.println("閉じたあと　　　：キャッシュに" + cache.size() + "件");
    }

    /** データベースから注文を読む代わりに、ここで作る。 */
    private static Order loadOrder() {
        Order order = new Order("A001");
        order.addItem(new OrderItem("ノート", 2));
        order.addItem(new OrderItem("ペン", 1));
        return order;
    }
}
