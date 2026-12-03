package com.example.objmem.day6;

import org.springframework.context.annotation.AnnotationConfigApplicationContext;

/**
 * 演習2：2人の会員が、同じころに問い合わせる（このファイルは変更しない）。
 * 実行する前に、予想を notes/day6.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise2Main {

    public static void main(String[] args) {
        // AppConfig のとおりに部品を作る、DI コンテナを用意する（終わったら自動で閉じる）
        try (AnnotationConfigApplicationContext context = new AnnotationConfigApplicationContext(AppConfig.class)) {
            InquiryService serviceForSato = context.getBean(InquiryService.class);
            InquiryService serviceForSuzuki = context.getBean(InquiryService.class);
            InquiryScreen satoScreen = new InquiryScreen(serviceForSato, new Member("佐藤", "東京"));
            InquiryScreen suzukiScreen = new InquiryScreen(serviceForSuzuki, new Member("鈴木", "大阪"));

            // 2人が、続けて確認ボタンを押す
            System.out.println("佐藤さんの画面：" + satoScreen.confirm("ノートはいつ届きますか"));
            System.out.println("鈴木さんの画面：" + suzukiScreen.confirm("ペンを返品したいです"));

            // そのあとで、それぞれが送信ボタンを押す
            System.out.println("佐藤さんの画面：" + satoScreen.send());
            System.out.println("鈴木さんの画面：" + suzukiScreen.send());
        }
    }
}
