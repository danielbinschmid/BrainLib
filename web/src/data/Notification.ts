/**
 * Defines a notification to add
 * Also has a onClose method which is called when the notification is closed
 */
 export interface Notification {
    /**
     * Icon of the snackbar
     */
    icon: string;
    /**
     * the color of the notification
     */
    color: string;
    /**
     * The message text of the notification
     */
    text: string;
    /**
     * The timeout (delay after which the notification is autoatically closed) in ms.
     * -1 if it should not be closed automatically
     */
    timeout: number;
    /**
     * Called when the snackar is closed
     * action = 'close_button' if the close button was used
     * action = 'timeout' if it was closed via timeout
     * action = 'exit' if the notification was closed because the site was exited
     * otherwise the text specified for the button is used
     */
    onClose?: (action: string | "close_button" | "timeout" | "exit") => Promise<void>;
    /**
     * Array of button definitions. Each button causes the snackar to close
     * icon: icon displayed in the button
     * text: the text the button displays
     * key: the value for the action parameter of the onClose function
     */
    buttons: { icon: string, text: string; key: string }[];
}