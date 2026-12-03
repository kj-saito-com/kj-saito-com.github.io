package com.example.algo.day10;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2の、想定最大の件数でのテスト（このファイルは変更しない）。
 * 30秒は、とても遅い処理が残っていないかを見分けるための時間で、業務の目標（10秒）ではない。
 * 遅いパソコンでも通るように、余裕を持たせている。目標に収まるかは、Exercise2GoalMain で確かめる。
 */
class NightlyJobLoadTest {

    private static final int MAX_ORDERS = 200_000;
    private static final Duration LIMIT = Duration.ofSeconds(30);

    /**
     * 中身はふつうの ArrayList。時間切れで割り込まれたあとに次の注文を読もうとすると、例外を投げる。
     * 時間切れになった遅い処理が、動き続けて、ほかのテストの邪魔をしないようにするため。
     */
    private static class StoppableList extends ArrayList<SalesOrder> {

        private static final long serialVersionUID = 1L;

        StoppableList(List<SalesOrder> orders) {
            super(orders);
        }

        @Override
        public Iterator<SalesOrder> iterator() {
            Iterator<SalesOrder> iterator = super.iterator();
            return new Iterator<>() {
                @Override
                public boolean hasNext() {
                    return iterator.hasNext();
                }

                @Override
                public SalesOrder next() {
                    checkNotStopped();
                    return iterator.next();
                }
            };
        }

        @Override
        public SalesOrder get(int index) {
            checkNotStopped();
            return super.get(index);
        }

        private static void checkNotStopped() {
            if (Thread.currentThread().isInterrupted()) {
                throw new IllegalStateException("時間切れなので、途中で止めました");
            }
        }
    }

    /** removeDuplicates の結果を StoppableList に入れ、そのあとのメソッドも、時間切れで止まるようにしたもの */
    private static class StoppableJob extends NightlyJob {

        @Override
        public List<SalesOrder> removeDuplicates(List<SalesOrder> orders) {
            return new StoppableList(super.removeDuplicates(orders));
        }
    }

    @Test
    @DisplayName("想定最大：注文20万件の夜間処理が、30秒以内に終わる")
    void maxOrders() {
        List<SalesOrder> received = new StoppableList(NightlyData.received(MAX_ORDERS));
        NightlyResult result = assertTimeoutPreemptively(LIMIT, () -> new StoppableJob().run(received),
                "30秒以内に終わりませんでした。Exercise2Main で測り、時間のかかっているメソッドを直してください");
        int distinct = new HashSet<>(received).size();
        assertEquals(distinct, result.csv().lines().count(), "CSV の行数が、重なりを除いた注文の件数と違います");
        assertEquals(distinct, result.shipments().stream().mapToInt(List::size).sum(), "便に載せた注文の件数が違います");
    }
}
