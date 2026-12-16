package rental;

/** 問い合わせの状態。 */
public enum InquiryStatus {
    // 未対応：まだ、だれも返信していない
    NOT_STARTED,
    // 対応中：スタッフが、返信の用意をしている
    IN_PROGRESS,
    // お客さんの返信待ち：スタッフが返信して、お客さんの返事を待っている
    WAITING_CUSTOMER,
    // 足す
    // 保留：社内で確認している
    ON_HOLD,
    // 完了：対応が終わった
    CLOSED
}
