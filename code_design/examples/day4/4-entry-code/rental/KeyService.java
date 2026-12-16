package rental;

/** 鍵のサービスにつなぐ部品。 */
public interface KeyService {
    // 予約の時間に使える、入室用の暗証番号を発行する。発行できなければ、例外を投げる
    String issueCode(Reservation r);
}
