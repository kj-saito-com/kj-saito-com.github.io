package com.example.algo.day9;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Queue;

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
        Map<String, Integer> moves = new HashMap<>();    // 駅 → from からの移動の回数。訪問済みの印も兼ねる
        Queue<String> queue = new ArrayDeque<>();
        moves.put(from, 0);
        queue.offer(from);
        while (!queue.isEmpty()) {
            String station = queue.poll();
            if (station.equals(to)) {
                return moves.get(station);
            }
            for (String next : neighbors.get(station)) {
                if (!moves.containsKey(next)) {
                    moves.put(next, moves.get(station) + 1);    // キューに入れるときに、印を付ける
                    queue.offer(next);
                }
            }
        }
        return -1;    // 行ける駅を全部調べても、to がなかった
    }

    /**
     * from から to まで、一番少ない移動で着く道順を、from と to も含めて、通る順に並べた新しいリストで返す。
     * 同じ回数の道順がいくつかあれば、どれを返してもよい。from と to が同じ駅なら、その駅だけのリスト、
     * 着けなければ、0件の新しいリストを返す。from と to は、neighbors のキーにある駅とする。
     */
    public List<String> route(String from, String to) {
        Map<String, String> previous = new HashMap<>();    // 駅 → 1つ前の駅。訪問済みの印も兼ねる
        Queue<String> queue = new ArrayDeque<>();
        previous.put(from, null);    // from には、1つ前の駅がない
        queue.offer(from);
        while (!queue.isEmpty()) {
            String station = queue.poll();
            if (station.equals(to)) {
                return pathTo(to, previous);
            }
            for (String next : neighbors.get(station)) {
                if (!previous.containsKey(next)) {
                    previous.put(next, station);
                    queue.offer(next);
                }
            }
        }
        return new ArrayList<>();    // 着けない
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
