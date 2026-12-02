package com.example.algo.day3;

import java.util.ArrayDeque;
import java.util.Objects;
import java.util.Queue;

/**
 * 演習2：印刷の待ち行列。受け付けた順に取り出す（キュー）。
 */
public class PrintQueue {

    // キューは ArrayDeque で作る。先頭から取り出しても、残りの要素をずらさない（O(1)）
    private final Queue<String> jobs = new ArrayDeque<>();

    /**
     * 印刷の依頼を受け付けて、列の最後に並べる。
     * job に null は渡せない（NullPointerException を投げる）。next() の null は「列が空」の合図に使うため。
     */
    public void submit(String job) {
        Objects.requireNonNull(job, "印刷の依頼に null は渡せません");
        jobs.offer(job);
    }

    /** 一番前（一番早く受け付けた）依頼を取り出して返す。列が空なら null を返す */
    public String next() {
        // poll は、空なら null を返す（remove は例外を投げる）
        return jobs.poll();
    }

    /** 並んでいる依頼の数 */
    public int size() {
        return jobs.size();
    }
}
