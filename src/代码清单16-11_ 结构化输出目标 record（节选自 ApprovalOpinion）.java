public record ApprovalOpinion(String summary, String reasoning, String suggestion) {

    /** 紧凑校验：三字段都非空白才算结构化输出合格。验证-修复循环据此决定
     *  是否进入 repair 重试。 */
    public boolean isComplete() {
        return summary != null && !summary.isBlank()
                && reasoning != null && !reasoning.isBlank()
                && suggestion != null && !suggestion.isBlank();
    }
}