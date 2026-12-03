package com.example.objmem.day7;

import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.List;

/**
 * 演習2：注文が、GC ルートからたどれるかを読む（このファイルは変更しない）。
 * 実行する前に、予想と理由を notes/day7.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 *
 * <p>WeakReference は、実体を指していても、回収のじゃまをしない特別な参照。
 * 指している実体が回収の対象になったと GC が判断すると、get() が null を返すようになる。
 * ここでは、それを調べるためだけに使う。
 */
public class Exercise2Main {

    private static final List<Order> HISTORY = new ArrayList<>();
    private static Order latest;
    private static OrderItem popular;

    // (a) ローカル変数だけが指す
    static WeakReference<Order> a() {
        Order order = new Order("A001");
        return new WeakReference<>(order);
    }

    // (b) static のリストに足す
    static WeakReference<Order> b() {
        Order order = new Order("B001");
        HISTORY.add(order);
        order = null;
        return new WeakReference<>(HISTORY.get(0));
    }

    // (c) static フィールドの矢印を、別の注文に付け替える（調べるのは C001）
    static WeakReference<Order> c() {
        Order order = new Order("C001");
        latest = order;
        latest = new Order("C002");
        return new WeakReference<>(order);
    }

    // (d) static のリストと static フィールドの両方から指し、リストからは取り除く
    static WeakReference<Order> d() {
        Order order = new Order("D001");
        HISTORY.add(order);
        latest = order;
        HISTORY.remove(order);
        return new WeakReference<>(order);
    }

    // (e) 注文の明細だけを、static フィールドから指す（調べるのは注文）
    static WeakReference<Order> e() {
        Order order = new Order("E001");
        order.addItem(new OrderItem("ノート", 2));
        popular = order.getItems().get(0);
        return new WeakReference<>(order);
    }

    public static void main(String[] args) throws InterruptedException {
        // どれも、メソッドが終わったあとで調べる
        report("(a)", a());
        report("(b)", b());
        report("(c)", c());
        report("(d)", d());
        report("(e)", e());
    }

    /** 回収を頼み、注文が回収の対象になったかを表示する。 */
    private static void report(String label, WeakReference<Order> order) throws InterruptedException {
        // System.gc() は、回収を「頼む」だけ。すぐに回収されるとは限らないので、何度か待つ（業務のコードでは呼ばない）
        for (int i = 0; i < 20 && order.get() != null; i++) {
            System.gc();
            Thread.sleep(10);
        }
        System.out.println(label + " " + (order.get() == null ? "回収の対象になった" : "残っている"));
    }
}
