package com.example.algo.day9;

/**
 * 演習4：商品を、決まった個数入りの箱にちょうど詰めるとき、一番少ない箱の数を求める。
 * たとえば、1個入り・3個入り・4個入りの箱で6個を送るなら、3個入りが2箱。
 */
public class BoxPlanner {

    /** slow が呼び出された回数 */
    private long calls;

    /**
     * 貪欲法：入るかぎり、大きい箱から順に使う（このメソッドは変更しない）。
     * 一番少ない箱の数になるとはかぎらない。余りが出たら、ほかの詰め方があっても -1 を返す。
     *
     * @param sizes 箱に入る個数（1以上。大きい順に並んでいて、重ならない）
     * @param count 商品の個数（0以上）
     */
    public int greedy(int[] sizes, int count) {
        int boxes = 0;
        int rest = count;
        for (int size : sizes) {
            boxes += rest / size;
            rest %= size;
        }
        return rest == 0 ? boxes : -1;
    }

    /**
     * 式のとおりの再帰：最後の1箱を、すべて試す（このメソッドは変更しない）。
     * 正しい答えになるが、同じ個数の答えを何度も計算するので、とても遅い。引数と戻り値は fewest と同じ。
     */
    public int slow(int[] sizes, int count) {
        calls++;
        if (count == 0) {
            return 0;
        }
        int best = -1;
        for (int size : sizes) {
            if (size <= count) {
                int rest = slow(sizes, count - size);    // 最後の1箱より前に詰める分
                if (rest != -1 && (best == -1 || rest + 1 < best)) {
                    best = rest + 1;
                }
            }
        }
        return best;
    }

    /** slow が呼び出された回数を返し、0 に戻す（このメソッドは変更しない） */
    public long takeCalls() {
        long result = calls;
        calls = 0;
        return result;
    }

    /**
     * 動的計画法：count 個をちょうど詰めるときの、一番少ない箱の数を返す。ちょうど詰められなければ -1 を返す。
     * 同じ大きさの箱は、何箱でも使える。count が 0 なら 0 を返す。
     *
     * @param sizes 箱に入る個数（1以上。大きい順に並んでいて、重ならない。1種類以上）。書き換えない
     * @param count 商品の個数（0以上、10,000,000以下）
     */
    public int fewest(int[] sizes, int count) {
        int[] boxes = new int[count + 1];    // boxes[n]：n 個をちょうど詰めるときの答え。boxes[0] は 0
        for (int n = 1; n <= count; n++) {
            int best = -1;
            for (int size : sizes) {
                if (size <= n && boxes[n - size] != -1) {    // 最後の1箱を、size 個入りにしてみる
                    int candidate = boxes[n - size] + 1;
                    if (best == -1 || candidate < best) {
                        best = candidate;
                    }
                }
            }
            boxes[n] = best;
        }
        return boxes[count];
    }
}
