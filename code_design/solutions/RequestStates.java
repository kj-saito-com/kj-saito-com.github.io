public class RequestStates {
    enum Status { PENDING, APPROVED, RETURNED, CANCELLED }
    enum Action { APPROVE, RETURN, RESUBMIT, CANCEL }

    static Status usingSwitch(Status current, Action action) {
        return switch (current) {
            case PENDING -> switch (action) {
                case APPROVE -> Status.APPROVED;
                case RETURN -> Status.RETURNED;
                case CANCEL -> Status.CANCELLED;
                default -> current;
            };
            case RETURNED -> action == Action.RESUBMIT ? Status.PENDING : current;
            case APPROVED, CANCELLED -> current;
        };
    }

    interface RequestState {
        Status status();
        RequestState after(Action action);
    }

    static class Pending implements RequestState {
        public Status status() { return Status.PENDING; }

        public RequestState after(Action action) {
            return switch (action) {
                case APPROVE -> new Finished(Status.APPROVED);
                case RETURN -> new Returned();
                case CANCEL -> new Finished(Status.CANCELLED);
                default -> this;
            };
        }
    }

    static class Returned implements RequestState {
        public Status status() { return Status.RETURNED; }

        public RequestState after(Action action) {
            return action == Action.RESUBMIT ? new Pending() : this;
        }
    }

    record Finished(Status status) implements RequestState {
        public RequestState after(Action action) { return this; }
    }

    static class Request {
        private RequestState state = new Pending();

        void apply(Action action) {
            state = state.after(action);
        }

        Status status() {
            return state.status();
        }
    }

    public static void main(String[] args) {
        boolean resubmission = compare("差し戻しの後に再提出",
                Action.RETURN, Action.RESUBMIT, Action.APPROVE);
        boolean finished = compare("承認済みの申請を取消操作", Action.APPROVE, Action.CANCEL);
        boolean cancelled = compare("取消後に再提出", Action.CANCEL, Action.RESUBMIT);
        if (!resubmission || !finished || !cancelled) {
            throw new AssertionError("差し戻しからの状態の移り方を確認してください");
        }
    }

    private static boolean compare(String label, Action... actions) {
        Status expected = Status.PENDING;
        var request = new Request();
        for (Action action : actions) {
            expected = usingSwitch(expected, action);
            request.apply(action);
            if (expected != request.status()) {
                System.out.println("NG " + label + "（" + action + " の後）");
                return false;
            }
        }
        System.out.println("OK " + label);
        return true;
    }
}
