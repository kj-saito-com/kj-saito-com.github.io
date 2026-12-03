package com.example.objmem.day8;

/**
 * 演習1：キャッシュが効くことと、件数の増え方を確かめる（このファイルは変更しない）。
 * 実行する前に、予想を notes/day8.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    private static final ProductDao DAO = new ProductDao();
    private static final ProductSearch SEARCH = new ProductSearch(DAO);   // アプリに1つ

    public static void main(String[] args) {
        // 同じ言葉で、2回検索する
        SEARCH.find("ノート");
        SEARCH.find("ノート");
        System.out.println("「ノート」を2回検索：データベースを読んだのは" + DAO.getReadCount() + "回");

        // 1000人が、それぞれ違う言葉で検索する
        for (int i = 1; i <= 1000; i++) {
            SEARCH.find("商品" + i);
        }
        System.out.println("1000人が違う言葉で検索：キャッシュに" + SEARCH.cacheSize() + "種類");
    }
}
