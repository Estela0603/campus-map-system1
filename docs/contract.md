# 请假提交接口契约（submitLeave）v1

更新日期：2026-12-03
说明：本文件是**契约测试的唯一依据**，测试从本文件的机器可读约定生成，不读取 index.html 的实现来推断字段。

```json
{
  "interface": "submitLeave",
  "transport": "页面表单提交（form#leave-form 的 submit 事件）",
  "fields": {
    "teacher":  { "type": "string", "required": true },
    "courseId": { "type": "string", "required": true },
    "date":     { "type": "string", "pattern": "YYYY-MM-DD", "required": true },
    "periods":  { "type": "array<int>", "min": 1, "max": 12, "required": true },
    "reason":   { "type": "string", "required": true }
  },
  "success": {
    "status": "待审批",
    "message": "提交成功，当前状态：待审批"
  },
  "errors": ["ERR_MISSING_FIELD", "ERR_PERIOD_INVALID", "ERR_TIME_PASSED"]
}
```

## 错误码含义（与 docs/api.md 的旧写法对照）
- `ERR_MISSING_FIELD`：必填字段缺失或为空（如未选关联课程 → 提示"请选择关联课程"）。
- `ERR_PERIOD_INVALID`：节次数组为空，或存在 1~12 以外的节次（当前实现为多选节次，旧文档中的"结束节次早于起始节次"已不再适用）。
- `ERR_TIME_PASSED`：关联课程的上课开始时间已过（提示"上课时间已过，不可请假。"）。

> 约定外的错误码不允许出现；测试会逐一核对实际抛出的错误码是否落在本文件 `errors` 列表内。
