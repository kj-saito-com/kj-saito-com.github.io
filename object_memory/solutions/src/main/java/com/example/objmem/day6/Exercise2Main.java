package com.example.objmem.day6;

import org.springframework.context.annotation.AnnotationConfigApplicationContext;

/**
 * 演習2：東京店と大阪店の売上を、順に CSV でダウンロードする（このファイルは変更しない）。
 * 実行する前に、予想を notes/day6.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise2Main {

    public static void main(String[] args) {
        // AppConfig のとおりに部品を作る、DI コンテナを用意する（終わったら自動で閉じる）
        try (AnnotationConfigApplicationContext context = new AnnotationConfigApplicationContext(AppConfig.class)) {
            // 佐藤さんが、東京店の売上をダウンロードする
            CsvDownload forSato = context.getBean(CsvDownload.class);
            System.out.println("佐藤さんのファイル");
            System.out.print(forSato.download("東京店"));

            // そのあとで、鈴木さんが、大阪店の売上をダウンロードする
            CsvDownload forSuzuki = context.getBean(CsvDownload.class);
            System.out.println("鈴木さんのファイル");
            System.out.print(forSuzuki.download("大阪店"));
        }
    }
}
