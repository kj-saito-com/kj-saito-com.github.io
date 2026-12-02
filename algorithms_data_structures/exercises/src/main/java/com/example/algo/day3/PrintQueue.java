package com.example.algo.day3;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * 演習2：印刷の待ち行列。受け付けた順に取り出す（キュー）。
 */
public class PrintQueue {

    // TODO: 演習2 このフィールドの型と、submit・next・size の中身を直す。
    //       今は ArrayList の先頭から remove(0) で取り出しているので、結果は正しいが、件数が多いと遅い。
    //       submit の1行目（null を受け付けない Objects.requireNonNull）は、そのまま残す。
    private final List<String> jobs = new ArrayList<>();

    /**
     * 印刷の依頼を受け付けて、列の最後に並べる。
     * job に null は渡せない（NullPointerException を投げる）。next() の null は「列が空」の合図に使うため。
     */
    public void submit(String job) {
        Objects.requireNonNull(job, "印刷の依頼に null は渡せません");
        jobs.add(job);
    }

    /** 一番前（一番早く受け付けた）依頼を取り出して返す。列が空なら null を返す */
    public String next() {
        if (jobs.isEmpty()) {
            return null;
        }
        return jobs.remove(0);
    }

    /** 並んでいる依頼の数 */
    public int size() {
        return jobs.size();
    }
}
