package com.example.algo.day9;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import java.util.Set;

/**
 * 演習3：「先に終わっていないといけないジョブ」の表から、夜間バッチのジョブを動かす順番を決める。
 */
public class JobOrder {

    /**
     * すべてのジョブを、1つずつ動かす順に並べた新しいリストで返す。どのジョブも、前提のジョブが全部終わってから動く。
     * この決まりを守っていれば、どの順番でもよい。
     *
     * @param prerequisites ジョブ → その前提のジョブ（先に終わっていないといけないジョブ）。すべてのジョブが、キーに入っている
     *                      （前提がなければ、空のリスト）。1つのリストの中で、同じジョブは重ならない。
     *                      null や、null の入った Map・リストは渡せない。読むだけで、書き換えない
     * @throws IllegalStateException 前提が循環していて、動かせないジョブがあるとき
     */
    public List<String> order(Map<String, List<String>> prerequisites) {
        Map<String, Integer> remaining = new HashMap<>();        // ジョブ → まだ終わっていない前提の数
        Map<String, List<String>> nextJobs = new HashMap<>();    // ジョブ → それを前提にしているジョブ
        for (Map.Entry<String, List<String>> entry : prerequisites.entrySet()) {
            remaining.put(entry.getKey(), entry.getValue().size());
            for (String prerequisite : entry.getValue()) {
                nextJobs.computeIfAbsent(prerequisite, k -> new ArrayList<>()).add(entry.getKey());
            }
        }

        Queue<String> queue = new ArrayDeque<>();    // 動かせるジョブ
        for (Map.Entry<String, Integer> entry : remaining.entrySet()) {
            if (entry.getValue() == 0) {
                queue.offer(entry.getKey());
            }
        }

        // TODO: 演習3 ここから下に、まちがいが2つある。見つけて直す。
        Set<String> visited = new HashSet<>(queue);
        List<String> order = new ArrayList<>();
        while (!queue.isEmpty()) {
            String job = queue.poll();
            order.add(job);
            for (String next : nextJobs.getOrDefault(job, List.of())) {
                if (visited.add(next)) {    // まだキューに入れていなければ、入れる
                    queue.offer(next);
                }
            }
        }
        return order;
    }
}
