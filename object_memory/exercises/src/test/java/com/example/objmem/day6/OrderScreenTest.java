package com.example.objmem.day6;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;

import java.lang.reflect.Field;
import java.util.Arrays;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class OrderScreenTest {

    private static final Member SATO = new Member("佐藤", "東京");
    private static final Member SUZUKI = new Member("鈴木", "大阪");

    @Test
    @DisplayName("1人だけが使うなら、その会員の案内が出る")
    void oneMember() {
        OrderScreen screen = new OrderScreen(SATO);
        assertEquals("佐藤さんの注文画面", screen.open());
        assertEquals("佐藤さんの注文（ノート）を、東京へお届けします", screen.order("ノート"));
    }

    @Test
    @DisplayName("1人ずつ順に使うなら、それぞれの会員の案内が出る")
    void oneByOne() {
        OrderScreen satoScreen = new OrderScreen(SATO);
        satoScreen.open();
        assertEquals("佐藤さんの注文（ノート）を、東京へお届けします", satoScreen.order("ノート"));
        OrderScreen suzukiScreen = new OrderScreen(SUZUKI);
        suzukiScreen.open();
        assertEquals("鈴木さんの注文（ペン）を、大阪へお届けします", suzukiScreen.order("ペン"));
    }

    @Test
    @DisplayName("2人が続けて画面を開いても、それぞれの会員の案内が出る")
    void twoMembers() {
        OrderScreen satoScreen = new OrderScreen(SATO);
        OrderScreen suzukiScreen = new OrderScreen(SUZUKI);
        satoScreen.open();
        suzukiScreen.open();
        assertEquals("佐藤さんの注文（ノート）を、東京へお届けします", satoScreen.order("ノート"),
                "佐藤さんの画面の案内が正しくありません。OrderService が会員をどこから取り出しているかを、図で確かめてください");
        assertEquals("鈴木さんの注文（ペン）を、大阪へお届けします", suzukiScreen.order("ペン"),
                "鈴木さんの画面の案内が正しくありません。OrderService が会員をどこから取り出しているかを、図で確かめてください");
    }

    @Test
    @DisplayName("OrderService の実体は、1つのまま")
    void singleService() {
        assertSame(OrderService.getInstance(), OrderService.getInstance(),
                "getInstance が、呼ぶたびに違う実体を返しています。OrderService は1つのまま、会員の渡し方を直してください");
    }

    @Test
    @DisplayName("OrderService のフィールドは、INSTANCE だけ")
    void serviceHasNoState() {
        List<String> names = Arrays.stream(OrderService.class.getDeclaredFields())
                .filter(field -> !field.isSynthetic())
                .map(Field::getName)
                .toList();
        assertEquals(List.of("INSTANCE"), names,
                "OrderService のフィールドが、INSTANCE だけになっていません。呼び出しごとに違うものは、引数で受け取ってください");
    }
}
