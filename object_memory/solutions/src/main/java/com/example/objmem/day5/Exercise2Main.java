package com.example.objmem.day5;

import java.util.HashMap;
import java.util.Map;

/**
 * 演習2：(a)〜(f) の予想を確かめる（このファイルは変更しない）。
 * 実行する前に、予想と理由を notes/day5.md に書く。
 */
public class Exercise2Main {

    /** 人数を数える。1人足すたびに、それまでの合計を返す */
    static class Counter {
        private int count = 0;

        int add() {
            count++;
            return count;
        }
    }

    /** 会場の入口。人が入るたびに、受け取った Counter で数える */
    static class Gate {
        private final Counter counter;

        Gate(Counter counter) {
            this.counter = counter;
        }

        int enter() {
            return counter.add();
        }
    }

    private static final Counter SHARED = new Counter();

    private static final Map<String, Counter> COUNTERS = new HashMap<>();

    static Counter create() {
        return new Counter();
    }

    static Counter shared() {
        return SHARED;
    }

    /** name の Counter を返す。まだなければ作って、Map に入れておく */
    static Counter counterOf(String name) {
        return COUNTERS.computeIfAbsent(name, key -> new Counter());
    }

    public static void main(String[] args) {
        Counter a1 = new Counter();
        Counter a2 = new Counter();
        a1.add();
        a1.add();
        System.out.println("(a) " + a2.add());

        create().add();
        create().add();
        System.out.println("(b) " + create().add());

        shared().add();
        shared().add();
        System.out.println("(c) " + shared().add());

        Counter d = create();
        Gate d1 = new Gate(d);
        Gate d2 = new Gate(d);
        d1.enter();
        d2.enter();
        System.out.println("(d) " + d1.enter());

        counterOf("east").add();
        counterOf("west").add();
        System.out.println("(e) " + counterOf("east").add());

        Counter f = new Counter();
        Gate f1 = new Gate(f);
        Gate f2 = new Gate(create());
        Gate f3 = new Gate(f);
        f1.enter();
        f2.enter();
        System.out.println("(f) " + f3.enter());
    }
}
