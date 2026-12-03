package com.example.objmem.day6;

/**
 * 演習1：2人の会員が、同じころに注文する（このファイルは変更しない）。
 * 実行する前に、予想を notes/day6.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        OrderScreen satoScreen = new OrderScreen(new Member("佐藤", "東京"));
        OrderScreen suzukiScreen = new OrderScreen(new Member("鈴木", "大阪"));

        // 2人が、続けて画面を開く
        System.out.println("佐藤さんの画面：" + satoScreen.open());
        System.out.println("鈴木さんの画面：" + suzukiScreen.open());

        // そのあとで、それぞれが注文ボタンを押す
        System.out.println("佐藤さんの画面：" + satoScreen.order("ノート"));
        System.out.println("鈴木さんの画面：" + suzukiScreen.order("ペン"));
    }
}
