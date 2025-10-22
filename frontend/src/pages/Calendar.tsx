import React from "react";
import { Tabs } from "antd";
import TaskCalendar from "../components/Calendar/TaskCalendar";
import GoogleCalendarIntegration from "../components/Calendar/GoogleCalendarIntegration";
import styles from "./Calendar.module.css";

const Calendar: React.FC = () => {
  return (
    <div className={styles.calendarPage}>
      <Tabs
        defaultActiveKey="1"
        items={[
          {
            key: "1",
            label: "My Calendar",
            children: <TaskCalendar />,
          },
          {
            key: "2",
            label: "Google Calendar Sync",
            children: <GoogleCalendarIntegration />,
          },
        ]}
      />
    </div>
  );
};

export default Calendar;
