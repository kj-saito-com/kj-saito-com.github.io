package com.example.objmem.day1;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotSame;

import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class DiscountSelectorTest {

    private static final String CHANGED =
            "元の注文一覧が変わっています。メソッドの中の orders がどのリストを指しているか、図で確かめてください";

    private final DiscountSelector selector = new DiscountSelector();

    private final Order a001 = new Order("A001", 3000);
    private final Order a002 = new Order("A002", 8000);
    private final Order a003 = new Order("A003", 12000);
    private final Order a004 = new Order("A004", 1500);

    @Test
    @DisplayName("割引対象（5,000円以上）の注文だけを、元の順番で返す")
    void returnsOnlyTargets() {
        Order justUnder = new Order("B001", 4999);
        Order justOn = new Order("B002", 5000);
        List<Order> orders = new ArrayList<>(List.of(a003, justUnder, justOn, a001, a002));
        assertEquals(List.of(a003, justOn, a002), selector.selectTargets(orders));
    }

    @Test
    @DisplayName("呼び出したあとも、元の注文一覧は変わらない")
    void keepsOriginalList() {
        List<Order> orders = new ArrayList<>(List.of(a001, a002, a003, a004));
        selector.selectTargets(orders);
        assertEquals(List.of(a001, a002, a003, a004), orders, CHANGED);
        assertEquals(List.of(3000, 8000, 12000, 1500), orders.stream().map(Order::getAmount).toList(),
                "注文の金額が変わっています。割引対象を抜き出すだけなので、注文の中身は変えません");
    }

    @Test
    @DisplayName("割引対象がなければ空のリストを返し、元の注文一覧は変わらない")
    void noTargets() {
        List<Order> orders = new ArrayList<>(List.of(a001, a004));
        assertEquals(List.of(), selector.selectTargets(orders));
        assertEquals(List.of(a001, a004), orders, CHANGED);

        // 注文が0件のときも、あとで元の注文一覧に足した注文が、戻り値に入ってこない
        List<Order> empty = new ArrayList<>();
        List<Order> targets = selector.selectTargets(empty);
        empty.add(a002);
        assertEquals(List.of(), targets,
                "元の注文一覧に足したら、戻り値のリストにも増えました。0件のときも、渡されたリストをそのまま返さないでください");
    }

    @Test
    @DisplayName("全部が割引対象でも、元の注文一覧とは別のリストを返す")
    void returnsAnotherList() {
        List<Order> orders = new ArrayList<>(List.of(a002, a003));
        List<Order> targets = selector.selectTargets(orders);
        assertEquals(List.of(a002, a003), targets);
        assertNotSame(orders, targets,
                "渡されたリストをそのまま返しています。あとで片方に足し引きすると、もう片方も変わります");
        // 元の注文一覧を空にしても、受け取った結果は変わらない
        orders.clear();
        assertEquals(List.of(a002, a003), targets,
                "元の注文一覧を変えたら、戻り値のリストも変わりました。新しいリストに入れて返してください");
    }
}
