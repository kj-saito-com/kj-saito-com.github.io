package com.example.algo.day6;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。
 * 速さは、時間ではなく、一覧の get が呼ばれた回数で確かめる（どのパソコンでも同じ回数になるため）。
 */
class ProductFinderTest {

    private final ProductFinder finder = new ProductFinder();

    /** 商品コードが P-0000001, P-0000003, P-0000005, … （奇数番号だけ）の商品を n 件作る */
    private static List<Product> products(int n) {
        List<Product> products = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            products.add(new Product(code(2 * i + 1), "商品" + i, 100));
        }
        return products;
    }

    private static String code(int number) {
        return String.format("P-%07d", number);
    }

    /** get の回数を数えながら探す。limit 回を超えたら失敗する */
    private int indexOf(List<Product> products, String code, int limit) {
        return finder.indexOf(new CountingList<>(products, limit), code);
    }

    @Test
    @DisplayName("1件から20件までのどの一覧でも、先頭・途中・最後のすべての商品を見つける")
    void findsEveryProduct() {
        for (int n = 1; n <= 20; n++) {
            List<Product> products = products(n);
            for (int i = 0; i < n; i++) {
                String code = code(2 * i + 1);
                assertEquals(i, indexOf(products, code, 100), n + "件の一覧で、" + code + " の添字が違います");
            }
        }
    }

    @Test
    @DisplayName("ない商品コードなら -1（先頭より小さい、間に入る、最後より大きい）")
    void notFound() {
        for (int n = 1; n <= 20; n++) {
            List<Product> products = products(n);
            for (int i = 0; i <= n; i++) {
                String code = code(2 * i);
                assertEquals(-1, indexOf(products, code, 100), n + "件の一覧に、" + code + " はありません");
            }
        }
    }

    @Test
    @DisplayName("商品コードの大小は、数としてではなく、文字列の順（compareTo の順）で比べる")
    void stringOrder() {
        // 文字列の順では、"P-10" は "P-9" より前、大文字の "P" は小文字の "a" より前になる
        List<String> codes = List.of("B-1", "P-10", "P-9", "a-1");
        List<Product> products = new ArrayList<>();
        for (String code : codes) {
            products.add(new Product(code, "商品", 100));
        }
        for (int i = 0; i < codes.size(); i++) {
            assertEquals(i, indexOf(products, codes.get(i), 100),
                    codes.get(i) + " の添字が違います。商品コードどうしを compareTo で比べているかを見直してください");
        }
    }

    @Test
    @DisplayName("一覧が空なら -1")
    void empty() {
        assertEquals(-1, indexOf(List.of(), code(1), 100));
    }

    @Test
    @DisplayName("10万件の一覧でも、get は60回以内で見つける")
    void fewGets() {
        List<Product> products = products(100_000);
        for (int i : new int[] {0, 1, 33_333, 49_999, 50_000, 77_777, 99_998, 99_999}) {
            assertEquals(i, indexOf(products, code(2 * i + 1), 60));
        }
    }

    @Test
    @DisplayName("10万件の一覧にないときも、get は60回以内で -1 を返す")
    void fewGetsWhenNotFound() {
        List<Product> products = products(100_000);
        for (int i : new int[] {0, 1, 33_333, 50_000, 99_999, 100_000}) {
            assertEquals(-1, indexOf(products, code(2 * i), 60));
        }
    }
}
