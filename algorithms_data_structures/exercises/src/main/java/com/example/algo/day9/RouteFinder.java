package com.example.algo.day9;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/**
 * 演習2：駅のつながりから、一番少ない駅数で着く道順を、幅優先探索で求める。
 */
public class RouteFinder {

    /** 駅 → その駅から1回で行ける駅 */
    private final Map<String, List<String>> neighbors;

    /**
     * @param neighbors 駅 → その駅から1回で行ける駅。すべての駅が、キーに入っている（行ける駅がなければ、空のリスト）。
     *                  一方通行のこともある。null や、null の入った Map・リストは渡せない。読むだけで、書き換えない
     */
    public RouteFinder(Map<String, List<String>> neighbors) {
        this.neighbors = neighbors;
    }

    /**
     * from から to まで、一番少なくて何回の移動で着くかを返す。from と to が同じ駅なら 0、着けなければ -1 を返す。
     * from と to は、neighbors のキーにある駅とする。
     */
    public int fewestMoves(String from, String to) {
        // TODO: 演習2-1 ここを、幅優先探索で書く。
        //       1. 「駅 → from からの移動の回数」の Map を作り、from を 0 回として入れる。キューにも from を入れる
        //       2. キューから駅を1つ取り出す。to なら、その回数を返す
        //       3. その駅から行ける駅のうち、まだ Map にない駅だけを、回数を1増やして Map に入れ、キューにも入れる
        //       4. キューが空になるまで、2 と 3 を繰り返す。空になったら、着けないので -1 を返す
        return -1;
    }

    /**
     * from から to まで、一番少ない移動で着く道順を、from と to も含めて、通る順に並べた新しいリストで返す。
     * 同じ回数の道順がいくつかあれば、どれを返してもよい。from と to が同じ駅なら、その駅だけのリスト、
     * 着けなければ、0件の新しいリストを返す。from と to は、neighbors のキーにある駅とする。
     */
    public List<String> route(String from, String to) {
        // TODO: 演習2-2 ここを書く。
        //       fewestMoves と同じ探し方で、回数の代わりに「駅 → 1つ前の駅」を Map に覚える（from の1つ前は null）。
        //       to に着いたら、下の pathTo に渡すと道順になる
        return new ArrayList<>();
    }

    /**
     * to から1つ前の駅を順にたどり、出発した駅から to までの順に並べた新しいリストを返す（このメソッドは変更しない）。
     *
     * @param previous 駅 → 1つ前の駅。出発した駅の値は null
     * @throws IllegalStateException 1つ前の駅をたどると、同じ駅に戻ってくるとき（印の付け方のまちがい）
     */
    private static List<String> pathTo(String to, Map<String, String> previous) {
        List<String> path = new ArrayList<>();
        for (String station = to; station != null; station = previous.get(station)) {
            if (path.size() == previous.size()) {
                throw new IllegalStateException("1つ前の駅をたどると、同じ駅に戻ってきます。"
                        + "印のある駅（出発した駅も含む）の、1つ前の駅を書き換えていないか見直してください");
            }
            path.add(station);
        }
        Collections.reverse(path);    // to から順に入っているので、逆にする
        return path;
    }
}
