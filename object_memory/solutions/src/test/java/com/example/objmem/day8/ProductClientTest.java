package com.example.objmem.day8;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.micrometer.core.instrument.Timer;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import java.util.List;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class ProductClientTest {

    private static final int COUNT = 1000;

    private final SimpleMeterRegistry registry = new SimpleMeterRegistry();
    private final ProductClient client = new ProductClient(new ApiCaller(registry));

    /** 記録カードに書いてある回数を、カードごとに返す。 */
    private List<Long> countsOnCards() {
        return registry.find("api.requests").timers().stream().map(Timer::count).toList();
    }

    @Test
    @DisplayName("商品を取得できる")
    void findsProduct() {
        assertEquals(new Product(5, "商品5"), client.findProduct(5));
        assertEquals(new Product(123, "商品123"), client.findProduct(123));
    }

    @Test
    @DisplayName("在庫の数を取得できる")
    void findsStock() {
        assertEquals(15, client.findStock(5));
        assertEquals(133, client.findStock(123));
    }

    @Test
    @DisplayName("同じ商品を何回取得しても、記録カードは1枚で、回数が増える")
    void sameProduct() {
        for (int i = 0; i < COUNT; i++) {
            client.findProduct(1);
        }
        assertEquals(List.of((long) COUNT), countsOnCards(), "カードごとの回数が違います");
    }

    @Test
    @DisplayName("違う商品を取得しても、「商品の取得」の記録カードは1枚")
    void oneCardForProducts() {
        for (int id = 1; id <= COUNT; id++) {
            assertEquals(new Product(id, "商品" + id), client.findProduct(id), "取得した商品が違います");
        }
        assertEquals(1, countsOnCards().size(), "「商品の取得」の記録カードが、1枚ではありません");
        assertEquals(COUNT, countsOnCards().get(0), "カードの回数に、全部の商品の分が数えられていません");
    }

    @Test
    @DisplayName("違う商品の在庫を取得しても、「在庫の取得」の記録カードは1枚")
    void oneCardForStocks() {
        for (int id = 1; id <= COUNT; id++) {
            assertEquals(id + 10, client.findStock(id), "取得した在庫の数が違います");
        }
        assertEquals(1, countsOnCards().size(), "「在庫の取得」の記録カードが、1枚ではありません");
        assertEquals(COUNT, countsOnCards().get(0), "カードの回数に、全部の商品の分が数えられていません");
    }

    @Test
    @DisplayName("「商品の取得」と「在庫の取得」は、別の記録カードに数える")
    void separateCards() {
        for (int id = 1; id <= COUNT; id++) {
            client.findProduct(id);
            client.findProduct(id);   // 商品は2回、在庫は1回。回数の違いで、カードを見分ける
            client.findStock(id);
        }
        assertEquals(2, countsOnCards().size(), "記録カードは、「商品の取得」と「在庫の取得」の2枚にしてください");
        assertEquals(List.of((long) COUNT, 2L * COUNT), countsOnCards().stream().sorted().toList(), "カードごとの回数が違います");
    }
}
