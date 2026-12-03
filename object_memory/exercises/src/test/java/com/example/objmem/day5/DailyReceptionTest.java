package com.example.objmem.day5;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.fail;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class DailyReceptionTest {

    @Test
    @DisplayName("1つの窓口だけで受け付けると、番号は順に進む")
    void oneDesk() {
        DailyReception reception = new DailyReception("0410");
        assertEquals("0410-001 ノート（Web）", reception.acceptFromWeb("ノート").toString());
        assertEquals("0410-002 ペン（Web）", reception.acceptFromWeb("ペン").toString());
    }

    @Test
    @DisplayName("Web と電話で受け付けても、番号は重複せず、受け付けた順に進む")
    void numbersAreUniqueAcrossDesks() {
        DailyReception reception = new DailyReception("0410");
        assertEquals("0410-001 ノート（Web）", reception.acceptFromWeb("ノート").toString());
        assertEquals("0410-002 ペン（電話）", reception.acceptFromPhone("ペン").toString(),
                "Web の続きの番号になっていません。2つの窓口が、同じ採番器を使っているかを、図で確かめてください");
        assertEquals("0410-003 消しゴム（Web）", reception.acceptFromWeb("消しゴム").toString());
        assertEquals("0410-004 定規（電話）", reception.acceptFromPhone("定規").toString());
    }

    @Test
    @DisplayName("別の日の受付処理は、別々に 001 から数える")
    void anotherDayCountsSeparately() {
        DailyReception april10 = new DailyReception("0410");
        assertEquals("0410-001", april10.acceptFromWeb("ノート").orderId(),
                "新しく作った受付処理の番号が 001 から始まっていません。採番器や番号を static にしていないかを確かめてください");
        DailyReception april11 = new DailyReception("0411");
        assertEquals("0411-001", april11.acceptFromWeb("ペン").orderId(),
                "別の日の番号が 001 から始まっていません。採番器は、1日の受付処理ごとに1つ作ってください");
        assertEquals("0410-002", april10.acceptFromWeb("消しゴム").orderId(),
                "別の日の受付処理の影響で、番号が変わりました。採番器は、1日の受付処理ごとに1つ作ってください");
    }

    @Test
    @DisplayName("窓口は、受け取った採番器で番号を付ける")
    void desksUseGivenGenerator() {
        OrderNumberGenerator generator = new OrderNumberGenerator("0501");
        generator.next();
        WebDesk webDesk = create(WebDesk.class, generator);
        PhoneDesk phoneDesk = create(PhoneDesk.class, generator);
        assertEquals("0501-002", webDesk.accept("ノート").orderId(), "WebDesk が、受け取った採番器を使っていません");
        assertEquals("0501-003", phoneDesk.accept("ペン").orderId(), "PhoneDesk が、受け取った採番器を使っていません");
    }

    /**
     * OrderNumberGenerator を受け取るコンストラクタで、窓口を作る。
     * new と書くと、直す前の雛形ではコンパイルできないので、実行するときにコンストラクタを探す。
     */
    private static <T> T create(Class<T> type, OrderNumberGenerator generator) {
        try {
            return type.getConstructor(OrderNumberGenerator.class).newInstance(generator);
        } catch (ReflectiveOperationException e) {
            return fail(type.getSimpleName() + " を、public " + type.getSimpleName()
                    + "(OrderNumberGenerator generator) で作れるようにしてください", e);
        }
    }
}
