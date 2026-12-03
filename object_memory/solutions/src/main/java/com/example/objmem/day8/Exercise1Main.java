package com.example.objmem.day8;

import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;

/**
 * 演習1：商品ページを表示したあとに、何が残っているかを数える（このファイルは変更しない）。
 * 実行する前に、予想を notes/day8.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    private static final MeterRegistry REGISTRY = new SimpleMeterRegistry();                    // アプリに1つ
    private static final ProductClient CLIENT = new ProductClient(new ApiCaller(REGISTRY));   // アプリに1つ

    public static void main(String[] args) {
        // 同じ商品のページを、1000回表示する
        for (int i = 1; i <= 1000; i++) {
            showPage(1);
        }
        System.out.println("商品1のページを1000回表示：記録カードは"
                + REGISTRY.getMeters().size() + "枚");

        // 商品1から商品1000まで、違う商品のページを1回ずつ表示する
        for (int id = 1; id <= 1000; id++) {
            showPage(id);
        }
        System.out.println("商品1〜1000のページを表示：記録カードは"
                + REGISTRY.getMeters().size() + "枚");

        System.out.println("GC のあとに残っている商品（Product）は"
                + HeapCounter.count(Product.class) + "個");
    }

    /** 商品ページを表示する。1ページで、商品と在庫を1回ずつ取得する。 */
    private static void showPage(int productId) {
        Product product = CLIENT.findProduct(productId);
        int stock = CLIENT.findStock(productId);
        String page = product.name() + "　在庫" + stock + "個";   // 画面に出す代わり
    }
}
