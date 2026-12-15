package rental.strategy;

import rental.Reservation;

/** 支払い方法ごとの処理の、共通の呼び方。 */
public interface Payment {
    // お客さんが、仮予約を確定したとき
    void onConfirm(Reservation r);

    // 確定した予約を、利用の前に取り消したとき
    void onCancel(Reservation r, int cancelFee);

    // 利用の当日に、時間を延ばしたとき
    void onExtend(Reservation r, int extraPrice);
}
