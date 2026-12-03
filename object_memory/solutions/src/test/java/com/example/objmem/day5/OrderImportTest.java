package com.example.objmem.day5;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.fail;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class OrderImportTest {

    private static List<String> importRows(OrderRow... rows) {
        OrderImport orderImport = new OrderImport();
        orderImport.run(List.of(rows));
        return orderImport.getErrors();
    }

    @Test
    @DisplayName("間違いのない行だけなら、エラーは0件")
    void noErrors() {
        assertEquals(List.of(), importRows(new OrderRow(1, "ノート", 2), new OrderRow(2, "ペン", 1)));
    }

    @Test
    @DisplayName("どのチェックで見つけたエラーも、見つけた順に入っている")
    void collectsErrorsFromAllCheckers() {
        assertEquals(
                List.of("2行目：商品名がありません", "3行目：数量は1以上にしてください",
                        "4行目：商品名がありません", "4行目：数量は1以上にしてください"),
                importRows(new OrderRow(1, "ノート", 2), new OrderRow(2, "", 1),
                        new OrderRow(3, "ペン", 0), new OrderRow(4, "", 0)),
                "見つけたエラーがそろっていません。チェックと取り込みが、同じ ErrorList を使っているかを、図で確かめてください");
    }

    @Test
    @DisplayName("別の取り込みのエラーは混ざらない")
    void anotherImportStartsEmpty() {
        importRows(new OrderRow(1, "", 0));
        assertEquals(List.of(), importRows(new OrderRow(1, "ノート", 1)),
                "前の取り込みのエラーが混ざりました。ErrorList は、1回の取り込みごとに1つ作ってください（static にしない）");
    }

    @Test
    @DisplayName("2つの取り込みを作っても、それぞれのエラーだけが入っている")
    void twoImportsKeepOwnErrors() {
        OrderImport first = new OrderImport();
        OrderImport second = new OrderImport();
        first.run(List.of(new OrderRow(1, "", 1)));
        second.run(List.of(new OrderRow(2, "ペン", 0)));
        assertEquals(List.of("1行目：商品名がありません"), first.getErrors(),
                "1つ目の取り込みのエラーが正しくありません。ErrorList を、取り込みごとに別々に持っているかを確かめてください（static にしない）");
        assertEquals(List.of("2行目：数量は1以上にしてください"), second.getErrors(),
                "2つ目の取り込みのエラーが正しくありません。ErrorList を、取り込みごとに別々に持っているかを確かめてください（static にしない）");
    }

    @Test
    @DisplayName("チェックは、受け取った入れ物にエラーを足す")
    void checkersUseGivenErrorList() {
        ErrorList errors = new ErrorList();
        ProductChecker productChecker = create(ProductChecker.class, errors);
        QuantityChecker quantityChecker = create(QuantityChecker.class, errors);
        productChecker.check(new OrderRow(5, "", 1));
        assertEquals(List.of("5行目：商品名がありません"), errors.getMessages(),
                "ProductChecker が、受け取った ErrorList を使っていません");
        quantityChecker.check(new OrderRow(6, "ペン", 0));
        assertEquals(List.of("5行目：商品名がありません", "6行目：数量は1以上にしてください"), errors.getMessages(),
                "QuantityChecker が、受け取った ErrorList を使っていません");
    }

    /**
     * ErrorList を受け取るコンストラクタで、チェックを作る。
     * new と書くと、直す前の雛形ではコンパイルできないので、実行するときにコンストラクタを探す。
     */
    private static <T> T create(Class<T> type, ErrorList errors) {
        try {
            return type.getDeclaredConstructor(ErrorList.class).newInstance(errors);
        } catch (ReflectiveOperationException e) {
            return fail(type.getSimpleName() + " を、new " + type.getSimpleName()
                    + "(errors) で作れるようにしてください（errors は ErrorList。コンストラクタは private にしない）", e);
        }
    }
}
