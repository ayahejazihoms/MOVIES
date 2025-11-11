document.addEventListener("DOMContentLoaded", function () {
  const movieCount = 8;  // عدّل الرقم حسب عدد الأفلام الحقيقي

  // أنشئ العنصر داخل الصفحة
  const counterBox = document.createElement("div");
  counterBox.innerHTML = `
    <div style="
      background: #2c3e50;
      color: white;
      padding: 15px;
      margin: 15px;
      border-radius: 8px;
      font-size: 1.5em;
      text-align: center;
    ">
      عدد الأفلام: <span id="movieCounter">8</span>
    </div>
  `;

  // أضف العنصر في أعلى الصفحة
  const target = document.querySelector(".content") || document.querySelector("#content-main") || document.body;
  target.prepend(counterBox);

  // شغّل العدّاد
  if (typeof CountUp !== 'undefined') {
    const counter = new CountUp('movieCounter', movieCount);
    if (!counter.error) {
      counter.start();
    } else {
      console.error(counter.error);
    }
  } else {
    console.error("CountUp.js غير محمّل");
  }
});
