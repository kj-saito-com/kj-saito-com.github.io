package rental.strategy;

import rental.Reservation;

/** 支払い方法ごとの処理の、共通の呼び方。 */
public interface Payment {
    void onConfirm(Reservation r);
    void onCancel(Reservation r, int cancelFee);
    void onExtend(Reservation r, int extraPrice);
}
