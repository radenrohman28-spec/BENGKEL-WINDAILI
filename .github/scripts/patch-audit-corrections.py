from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")

def replace_once(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one match, found {count}")
    source = source.replace(old, new, 1)

# Canceled records remain in the event history but are excluded from every balance calculation.
replace_once(
    "function $t(e){let t=t=>e.transactions.filter(e=>e.type===t).reduce((e,t)=>e+t.amount,0),",
    "function $t(e){let t=t=>e.transactions.filter(e=>e.type===t&&!e.voided).reduce((e,t)=>e+t.amount,0),",
    "exclude canceled transactions from account totals",
)
replace_once(
    "employees.map(t=>{let n=e.transactions.filter(e=>e.employeeId===t.id),",
    "employees.map(t=>{let n=e.transactions.filter(e=>e.employeeId===t.id&&!e.voided),",
    "exclude canceled transactions from employee totals",
)

# Keep the original note visible; identify voided and corrected copies directly in the ledger.
replace_once(
    "children:e.note}),(0,L.jsxs)(`p`,{className:`font-display text-sm font-extrabold `+(e.type===`setoran`||e.type===`deposit`?`text-emerald-700`:e.type===`expense`?`text-orange-700`:`text-ink`),",
    "children:e.voided?e.note+` — DIBATALKAN: `+(e.voidReason||`Alasan tidak dicatat`):e.correctionReason?e.note+` — KOREKSI dari `+(e.correctedFromEmployeeName||`karyawan sebelumnya`)+`: `+e.correctionReason:e.note}),(0,L.jsxs)(`p`,{className:`font-display text-sm font-extrabold `+(e.voided?`text-muted line-through`:e.type===`setoran`||e.type===`deposit`?`text-emerald-700`:e.type===`expense`?`text-orange-700`:`text-ink`),",
    "show audit note on each transaction",
)
replace_once(
    "(0,L.jsx)(`button`,{onClick:()=>n(e),\"aria-label\":`Hapus transaksi `+e.note,",
    "!e.voided&&(0,L.jsx)(`button`,{onClick:()=>n(e),\"aria-label\":`Batalkan transaksi `+e.note,",
    "hide cancel action for already canceled records",
)

# Two additional pieces of modal state hold the required reason and optional corrected employee.
replace_once(
    "[we,D]=(0,I.useState)(``),Te=(0,I.useRef)(null),",
    "[we,D]=(0,I.useState)(``),[auditReason,setAuditReason]=(0,I.useState)(``),[correctTo,setCorrectTo]=(0,I.useState)(``),Te=(0,I.useRef)(null),",
    "add audit dialog state",
)
old_callbacks = "onDelete:e=>{g({type:`delete`,transaction:e}),T(``)}"
new_callbacks = "onDelete:e=>{setAuditReason(``),setCorrectTo(``),g({type:`delete`,transaction:e}),T(``)}"
if source.count(old_callbacks) != 2:
    raise SystemExit(f"expected two delete callbacks, found {source.count(old_callbacks)}")
source = source.replace(old_callbacks, new_callbacks)

# Canceled amounts remain visible as struck-through audit entries but do not inflate active totals.
replace_once(
    "Xe=je.reduce((e,t)=>e+t.amount,0),",
    "Xe=je.reduce((e,t)=>e+(t.voided?0:t.amount),0),",
    "exclude canceled entries from history nominal total",
)
replace_once(
    "[`Tanggal`,`Jenis`,`Karyawan / pihak`,`Keterangan`,`Nominal (Rp)`],...je.map(e=>[e.date,an[e.type],c.employees.find(t=>t.id===e.employeeId)?.name||([`winday`,`payment`].includes(e.type)?`WINDAY`:`Kas perusahaan`),e.note,e.amount])",
    "[`Tanggal`,`Jenis`,`Karyawan / pihak`,`Keterangan`,`Nominal (Rp)`,`Status`,`Alasan pembatalan / koreksi`],...je.map(e=>[e.date,an[e.type],c.employees.find(t=>t.id===e.employeeId)?.name||([`winday`,`payment`].includes(e.type)?`WINDAY`:`Kas perusahaan`),e.note,e.amount,e.voided?`Dibatalkan`:e.correctionReason?`Dikoreksi`:`Aktif`,e.voidReason||e.correctionReason||``])",
    "include audit state and reason in CSV export",
)

# Replace permanent deletion with auditable cancel/correct behavior.
start = source.find("h.type===`delete`&&(0,L.jsxs)(L.Fragment,{children:[")
end = source.find(",h.type===`employee`&&", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate existing delete-confirmation modal")
new_block = '''h.type===`delete`&&(0,
    L.jsxs)(L.Fragment,
    {children:[(0,
    L.jsxs)(`p`,
    {className:`text-sm leading-6 text-muted`,
    children:[`Catatan `,
    (0,
    L.jsx)(`strong`,
    {className:`text-ink`,
    children:h.transaction.note}),
    ` senilai `,
    (0,
    L.jsx)(`strong`,
    {className:`text-ink`,
    children:M(h.transaction.amount)}),
    ` tidak dihapus permanen. Catatan lama dan alasan tetap tersimpan; saldo aktif akan dihitung ulang.`]}),
    (0,
    L.jsx)(`p`,
    {className:`mt-3 text-xs leading-6 text-muted`,
    children:`Jika transaksi masuk ke karyawan yang keliru, pilih nama yang benar di bawah. Catatan lama akan ditandai dibatalkan dan salinan koreksi tertaut akan dibuat.`}),
    (0,
    L.jsxs)(`div`,
    {className:`mt-4`,
    children:[(0,
    L.jsx)(`label`,
    {htmlFor:`audit-reason`,
    className:`mb-2 block text-sm font-semibold`,
    children:`Alasan pembatalan / koreksi`}),
    (0,
    L.jsx)(`textarea`,
    {id:`audit-reason`,
    required:!0,
    minLength:3,
    maxLength:250,
    rows:3,
    value:auditReason,
    onChange:e=>setAuditReason(e.target.value),
    placeholder:`Contoh: belanja ini seharusnya dicatat untuk Karyawan A`,
    className:Mn})]}),
    h.transaction.employeeId&&[`deposit`,
    `expense`].includes(h.transaction.type)&&(0,
    L.jsxs)(`div`,
    {className:`mt-4`,
    children:[(0,
    L.jsx)(`label`,
    {htmlFor:`correct-employee`,
    className:`mb-2 block text-sm font-semibold`,
    children:`Karyawan yang benar (opsional)`}),
    (0,
    L.jsxs)(`select`,
    {id:`correct-employee`,
    value:correctTo,
    onChange:e=>setCorrectTo(e.target.value),
    className:Mn,
    children:[(0,
    L.jsx)(`option`,
    {value:``,
    children:`Jangan pindahkan — hanya batalkan`}),
    c.employees.filter(e=>e.id!==h.transaction.employeeId).map(e=>(0,
    L.jsx)(`option`,
    {value:e.id,
    children:e.name},
    e.id))]}),
    (0,
    L.jsx)(`p`,
    {className:`mt-2 text-xs leading-5 text-muted`,
    children:`Pilih karyawan lain untuk langsung membuat transaksi pengganti yang tertaut ke catatan lama.`})]}),
    be&&(0,
    L.jsx)(`p`,
    {role:`alert`,
    className:`mt-3 rounded-xl bg-rose-50 p-3 text-sm leading-6 text-rose-800`,
    children:be}),
    (0,
    L.jsxs)(`div`,
    {className:`mt-6 flex flex-wrap gap-3`,
    children:[(0,
    L.jsx)(F,
    {secondary:!0,
    className:`flex-1`,
    onClick:Le,
    children:`Batal`}),
    (0,
    L.jsxs)(F,
    {className:`flex-1 !bg-rose-600 hover:!bg-rose-700`,
    onClick:async()=>{let reason=auditReason.trim();if(reason.length<3){T(`Tuliskan alasan minimal 3 karakter agar jejak koreksi jelas.`);return}if(reason.length>250){T(`Alasan maksimal 250 karakter.`);return}let original=h.transaction,
    voided={...original,
    voided:!0,
    voidReason:reason,
    voidedAt:Date.now()},
    transactions=c.transactions.map(e=>e.id===original.id?voided:e),
    employeeName=c.employees.find(e=>e.id===original.employeeId)?.name||``;if(correctTo&&original.employeeId&&[`deposit`,
    `expense`].includes(original.type)&&correctTo!==original.employeeId){let target=c.employees.find(e=>e.id===correctTo);if(!target){T(`Pilih karyawan tujuan yang masih terdaftar.`);return}let replacement={...original,
    id:rn(),
    employeeId:target.id,
    createdAt:Date.now(),
    voided:!1,
    voidReason:null,
    voidedAt:null,
    correctsTransactionId:original.id,
    correctionReason:reason,
    correctedFromEmployeeName:employeeName};voided.correctedToTransactionId=replacement.id;transactions.push(replacement)}let validation=j({...c,
    transactions});if(validation){T(validation);return}await ze({...c,
    transactions})&&(Le(),
    setAuditReason(``),
    setCorrectTo(``),
    Re(correctTo?`Catatan lama dibatalkan dengan alasan dan transaksi koreksi dibuat untuk karyawan yang dipilih. Riwayat tetap tersimpan.`:`Transaksi dibatalkan dengan alasan. Riwayat tetap tersimpan dan saldo dihitung ulang.`))},
    children:[(0,
    L.jsx)(It,
    {size:16}),
    correctTo?`Simpan koreksi`: `Batalkan, simpan alasan`]})]})]})'''
source = source[:start] + new_block + source[end:]

# Make the dialog title match the new non-destructive action.
replace_once(
    "delete:`Hapus transaksi?`",
    "delete:`Batalkan / koreksi transaksi?`",
    "rename transaction action dialog",
)

if "DIBATALKAN: " not in source or "correctsTransactionId" not in source:
    raise SystemExit("Audit markers missing after transformation")
if "c.transactions.filter(e=>e.id!==h.transaction.id)" in source:
    raise SystemExit("Permanent transaction deletion still exists")

out = Path(sys.argv[2])
out.write_text(source, encoding="utf-8")
print(f"patched {out} ({len(source)} bytes)")
