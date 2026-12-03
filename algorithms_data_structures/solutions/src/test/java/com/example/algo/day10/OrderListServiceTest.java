package com.example.algo.day10;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3のテスト（このファイルは変更しない）。SQL の速さではなく、送った回数を数える。
 */
class OrderListServiceTest {

    /** 会員を n 人作る。M-0 の名前は「会員0」 */
    private static MemberTable table(int n) {
        List<Member> members = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            members.add(new Member("M-" + i, "会員" + i));
        }
        return new MemberTable(members);
    }

    /** 注文を n 件作る。会員は、M-0 から M-(memberCount - 1) までを順に繰り返す */
    private static List<SalesOrder> orders(int n, int memberCount) {
        List<SalesOrder> orders = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            orders.add(new SalesOrder("O-" + i, "M-" + i % memberCount, 100));
        }
        return orders;
    }

    @Test
    @DisplayName("結果：注文の順に、会員の名前が付く")
    void lines() {
        List<SalesOrder> orders = List.of(new SalesOrder("O-3", "M-2", 100), new SalesOrder("O-1", "M-0", 100), new SalesOrder("O-2", "M-2", 100));
        assertEquals(List.of("O-3 会員2", "O-1 会員0", "O-2 会員2"), new OrderListService(table(5)).toLines(orders));
    }

    @Test
    @DisplayName("結果：会員の表に行がなければ（退会）")
    void missingMember() {
        List<SalesOrder> orders = List.of(new SalesOrder("O-1", "M-9", 100), new SalesOrder("O-2", "M-1", 100));
        assertEquals(List.of("O-1 （退会）", "O-2 会員1"), new OrderListService(table(5)).toLines(orders));
    }

    @Test
    @DisplayName("回数：注文が50件で、会員が50人なら、SQL は1回")
    void oneSql() {
        MemberTable table = table(50);
        assertEquals("O-49 会員49", new OrderListService(table).toLines(orders(50, 50)).get(49));
        assertEquals(1, table.sqlCount(), "送った SQL の回数が違います");
    }

    @Test
    @DisplayName("回数：同じ会員の注文が多ければ、会員の種類の数で決まる")
    void distinctMembers() {
        MemberTable table = table(1_000);
        assertEquals("O-4999 会員999", new OrderListService(table).toLines(orders(5_000, 1_000)).get(4_999));
        assertEquals(1, table.sqlCount(), "会員は1,000人なので、重ならないように集めれば1回で済みます");
    }

    @Test
    @DisplayName("回数：会員が2,500人なら、1,000人ずつに分けて3回。最後の会員まで名前が付く")
    void splitIds() {
        MemberTable table = table(2_500);
        List<String> lines = new OrderListService(table).toLines(orders(2_500, 2_500));
        for (int i = 0; i < 2_500; i++) {
            assertEquals("O-" + i + " 会員" + i, lines.get(i));
        }
        assertEquals(3, table.sqlCount(), "送った SQL の回数が違います");
    }

    @Test
    @DisplayName("回数：会員がちょうど2,000人なら、2回")
    void exactlyTwo() {
        MemberTable table = table(2_000);
        assertEquals("O-1999 会員1999", new OrderListService(table).toLines(orders(2_000, 2_000)).get(1_999));
        assertEquals(2, table.sqlCount(), "送った SQL の回数が違います");
    }

    @Test
    @DisplayName("回数：注文が0件なら、SQL を送らない")
    void noOrders() {
        MemberTable table = table(5);
        assertEquals(List.of(), new OrderListService(table).toLines(List.of()));
        assertEquals(0, table.sqlCount());
    }
}
