import AssistantPage from "./pages/AssistantPage";

// Single place that lists the app's pages. To add one later (Home, Student Dashboard,
// Academic Explorer, Notifications, Calendar, Profile): create a file in src/pages/
// and add an entry here - the router and header navigation pick it up automatically.
export const routes = [
  { path: "/", label: "AI Assistant", element: <AssistantPage /> },
];
