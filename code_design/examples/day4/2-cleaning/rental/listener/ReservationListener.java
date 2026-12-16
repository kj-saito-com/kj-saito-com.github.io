package rental.listener;

import rental.Reservation;

/** 予約の確定・取消を、知らせてもらう受け手の決まり。 */
public interface ReservationListener {
    // 予約が確定したとき（保存できたあと）
    void confirmed(Reservation r);

    // 確定した予約が、取り消されたとき（保存できたあと）
    void cancelled(Reservation r);
}
