package com.example.objmem.day7;

/**
 * 演習1：同じ人が、続けて2回注文する（このファイルは変更しない）。
 * 実行する前に、予想を notes/day7.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        OrderScreen screen = new OrderScreen();
        SessionStore.login("S001", "佐藤");

        // 1回目の注文
        System.out.println(screen.addItem(SessionStore.get("S001"), "ノート", 2));
        System.out.println(screen.complete(SessionStore.get("S001")));

        // しばらくして、ログインしたまま、2回目の注文をする
        System.out.println(screen.addItem(SessionStore.get("S001"), "ペン", 1));
        System.out.println(screen.complete(SessionStore.get("S001")));
    }
}
