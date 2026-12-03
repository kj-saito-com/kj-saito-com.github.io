package com.example.objmem.day6;

/**
 * 1人の会員が、「画面を開いて、注文ボタンを押す」を何度もくり返す処理（このファイルは変更しない）。
 * スレッド1つにつき、1つ作る。
 */
public class OrderTask implements Runnable {

    private final Member member;
    private final int times;
    private int wrongCount = 0;         // 間違った案内が出た回数
    private boolean finished = false;   // 最後までくり返したか

    public OrderTask(Member member, int times) {
        this.member = member;
        this.times = times;
    }

    /** スレッドが動かす処理。 */
    @Override
    public void run() {
        String expected = member.name() + "さんの注文（ノート）を、" + member.address() + "へお届けします";
        for (int i = 0; i < times; i++) {
            OrderScreen screen = new OrderScreen(member);
            screen.open();
            if (!screen.order("ノート").equals(expected)) {
                wrongCount++;
            }
        }
        finished = true;
    }

    /** 間違った案内が出た回数を返す（スレッドが終わってから呼ぶ）。 */
    public int getWrongCount() {
        if (!finished) {
            // 途中で例外が起きて終わったときに、「0回」と表示しないようにする
            throw new IllegalStateException(member.name() + "さんの処理が、最後まで終わっていません");
        }
        return wrongCount;
    }
}
