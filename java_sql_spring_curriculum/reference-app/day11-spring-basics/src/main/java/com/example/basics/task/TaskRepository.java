package com.example.basics.task;

import java.util.List;

/**
 * タスクを取り出す部品の「約束（インタフェース）」。
 * TaskService はこのインタフェースだけを知っていて、実際にどのクラスが使われるかは知らない。
 */
public interface TaskRepository {

    /** 未完了のタスクのタイトルを返す。 */
    List<String> findUnfinishedTitles();
}
