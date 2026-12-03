package com.example.objmem.day5;

import java.util.HashMap;
import java.util.Map;

/**
 * 演習2：(a)〜(f) の予想を確かめる（このファイルは変更しない）。
 * 実行する前に、予想と理由を notes/day5.md に書く。
 */
public class Exercise2Main {

    /** 呼ぶたびに 1、2、3…と返す */
    static class Counter {
        private int count = 0;

        int next() {
            count++;
            return count;
        }
    }

    /** 受付係。受け取った Counter で番号を出す */
    static class Clerk {
        private final Counter counter;

        Clerk(Counter counter) {
            this.counter = counter;
        }

        int serve() {
            return counter.next();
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
        a1.next();
        a1.next();
        System.out.println("(a) " + a2.next());

        create().next();
        create().next();
        System.out.println("(b) " + create().next());

        shared().next();
        shared().next();
        System.out.println("(c) " + shared().next());

        Counter d = create();
        Clerk d1 = new Clerk(d);
        Clerk d2 = new Clerk(d);
        d1.serve();
        d2.serve();
        System.out.println("(d) " + d1.serve());

        counterOf("web").next();
        counterOf("phone").next();
        System.out.println("(e) " + counterOf("web").next());

        Counter f = new Counter();
        Clerk f1 = new Clerk(f);
        Clerk f2 = new Clerk(create());
        Clerk f3 = new Clerk(f);
        f1.serve();
        f2.serve();
        System.out.println("(f) " + f3.serve());
    }
}
