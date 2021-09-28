import { PluginFunction, PluginObject } from "vue";
import Vue from "vue";
import { Notification } from "@/data/Notification";

/**
 * Adding the type of the plugin to the declaration of the Vue init options
 */
declare module "vue/types/options" {
    export interface ComponentOptions<
        V extends Vue,
        Data = DefaultData<V>,
        Methods = DefaultMethods<V>,
        Computed = DefaultComputed,
        PropsDef = PropsDefinition<DefaultProps>,
        Props = DefaultProps
    > {
        notifications?: NotificationHandler;
    }
}

/**
 * Adding the type of the $notifications object to the Vue interface
 */
declare module "vue/types/vue" {
    export interface Vue {
        $notifications: NotificationHandler;
    }
}

/**
 * Plugin class for handling opening of popup messages using registered open function
 * To use the plugin, call `Vue.use(PopupHandler)`, create a new instance of the plugin and pass it in the vue options
 */
export class NotificationHandler {
    /**
     * Function that is called to add another notification
     */
    public addFunction?: (notification: Notification) => any;

    /**
     * Shows a notification if possible
     * @param notification 
     */
    public showNotification(notification: Notification): void {
        if (this.addFunction != undefined) {
            this.addFunction(notification);
        }
    }

    /**
     * Shows an error notification
     * @param message The message to display
     */
    public showError(message: string): void {
        this.showNotification({
            icon: "mdi-alert-circle-outline",
            color: "error",
            text: message,
            timeout: 7500,
            buttons: []
        });
    }

    /**
     * DON'T USE! INTERNAL INSTALL FUNCTION
     *
     * Called by Vue when the plugin is used for the first time by calling `Vue.use(PopupHandler)`
     * Installs a handler to the beforeCreate event to instert the `$popupHandler` object to every component
     */
    static install: PluginFunction<never> = vue => {
        Vue.mixin({
            beforeCreate() {
                const options = this.$options as any;
                if (options.notifications) {
                    this.$notifications = Vue.observable(options.notifications);
                } else {
                    this.$notifications =
                        (options.parent && options.parent.$notifications) ||
                        this;
                }
            }
        });
    };
}

/**
 * Installs and initiates the plugin by telling Vue about it
 */
Vue.use(NotificationHandler);

/**
 * Creates the instance of the plugin to be used
 */
export const notifications = new NotificationHandler();