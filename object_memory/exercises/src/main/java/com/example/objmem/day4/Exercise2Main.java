package com.example.objmem.day4;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習2：(a)〜(f) の予想を確かめる（このファイルは変更しない）。
 * 実行する前に、予想と理由を notes/day4.md に書く。
 */
public class Exercise2Main {

    /** 作業1件。終わったかどうかは、あとから変えられる */
    static class Task {
        private final String title;
        private boolean done;

        Task(String title) {
            this.title = title;
        }

        Task(Task other) {
            this.title = other.title;
            this.done = other.done;
        }

        void finish() {
            done = true;
        }

        @Override
        public String toString() {
            return title + (done ? "：済" : "：未");
        }
    }

    static List<Task> newTasks() {
        List<Task> tasks = new ArrayList<>();
        tasks.add(new Task("見積もり"));
        tasks.add(new Task("発注"));
        return tasks;
    }

    public static void main(String[] args) {
        List<Task> a = newTasks();
        List<Task> copyA = a;
        copyA.remove(0);
        System.out.println("(a) " + a);

        List<Task> b = newTasks();
        List<Task> copyB = new ArrayList<>(b);
        copyB.remove(0);
        copyB.get(0).finish();
        System.out.println("(b) " + b);

        List<Task> c = newTasks();
        List<Task> copyC = c.stream().filter(task -> task.title.equals("発注")).toList();
        copyC.get(0).finish();
        System.out.println("(c) " + c);

        List<Task> d = newTasks();
        List<Task> copyD = d.stream().map(task -> new Task(task)).toList();
        d.get(0).finish();
        System.out.println("(d) " + copyD);

        List<Task> e = newTasks();
        List<Task> copyE = new ArrayList<>(e);
        copyE.set(0, new Task("検品"));
        System.out.println("(e) " + e);

        int[][] f = { {1, 2}, {3, 4} };
        int[][] copyF = f.clone();
        copyF[0][0] = 99;
        copyF[1] = new int[] {5, 6};
        System.out.println("(f) " + f[0][0] + " と " + f[1][0]);
    }
}
