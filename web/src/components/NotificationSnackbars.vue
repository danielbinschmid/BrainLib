<template>
    <div>
        <div v-for="(snackbar, idx) in snackbars" :key="snackbar.key">
            <component :is="'style'">
                .snackbars-{{ idx }} > .v-snack__wrapper { 
                    bottom:{{ idx * 60 }}px; 
                    transition: bottom 0.5s 
                }
            </component>
            <v-snackbar
                v-model="snackbar.isOpen"
                :color="snackbar.definition.color"
                :key="snackbar.key"
                :timeout="-1"
                :class="`snackbars-${idx}`"
                transition="slide-x-transition"
            >
                <template v-slot:default>
                    <slot :message="snackbar.definition.text">
                        {{ snackbar.definition.text }}
                    </slot>
                    <component :is="'style'" v-if="snackbar.definition.timeout > 0">
                        .progress-bar-{{ snackbar.definition.timeout }} {
                            animation-duration: {{ snackbar.definition.timeout }}ms
                        }
                    </component>
                    <div
                        v-if="snackbar.definition.timeout > 0"
                        class="progress-bar-wrapper"
                    >
                        <div :class="`progress-bar progress-bar-${snackbar.definition.timeout}`"/>
                    </div>
                </template>
                <template v-slot:action>
                    <slot>
                        <div
                            v-for="(btn, btn_id) in [
                                ...snackbar.definition.buttons,
                                { icon: 'mdi-close-circle-outline', text: 'Close', key: 'close_button' }
                            ]"
                            :key="btn_id"
                        >
                            <v-tooltip top>
                                <template v-slot:activator="{ on, attrs }">
                                    <v-btn
                                        icon
                                        @click="removeSnackbar(snackbar.key, btn.key)"
                                        v-bind="attrs"
                                        v-on="on"
                                    >
                                        <v-icon>
                                            {{ btn.icon }}
                                        </v-icon>
                                    </v-btn>
                                </template>
                                <span>
                                    {{ btn.text }}
                                </span>
                            </v-tooltip>
                        </div>
                    </slot>
                </template>
            </v-snackbar>
        </div>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Notification } from "@/data/Notification";

/**
 * Component to show multiple snackbars at the bottom of a page
 * The snackbars are stacked.
 * Only one Snackbars component per page is supported!
 */
@Component({
    name: "NotificationSnackbars"
})
export default class NotificationSnackbars extends Vue {
    /**
     * the list of all visible snackbars
     * if a snackbar is closed, it must be removed from the list
     */
    private snackbars: SnackbarWrapper[] = [];

    /**
     * the id counter for the snackbars
     */
    private idCounter = 0;

    /**
     * Called on component create
     */
    created(): void {
        if (this.$notifications) {
            this.$notifications.addFunction = this.addSnackbar.bind(this);
        }
    }

    /**
     * Executed before mount
     * Adds the cleanup handler
     */
    private beforeMount() {
        window.addEventListener("beforeunload", this.cleanup);
        this.$once("hook:beforeDestroy", () => {
            window.removeEventListener("beforeunload", this.cleanup);
        });
    }

    /**
     * Closes all snackbars
     */
    private cleanup(): void {
        for (const notification of this.snackbars) {
            const definition = notification.definition;
            if (definition.onClose != undefined) {
                definition.onClose("exit");
            }
        }
    }

    /**
     * Adds the snackbar specified by the definition
     *
     * @param snackbar defines the snackbar to add
     */
    public addSnackbar(snackbar: Notification): void {
        const wrapper = {
            isOpen: false,
            key: this.idCounter,
            definition: snackbar
        };
        this.snackbars.push(wrapper);
        this.idCounter++;
        if (snackbar.timeout >= 0) {
            setTimeout(() => {
                this.removeSnackbar(wrapper.key, "timeout");
            }, snackbar.timeout);
        }
        this.$nextTick(() => {
            wrapper.isOpen = true;
        });
    }

    /**
     * Removes a snackbar from the snackbar stack
     * Also calls the onClose method with the specified action
     *
     * #@param key the id of the snackbar to remove. Not the index
     * @param action the action which closed the snacbar, used to call onClose
     */
    private async removeSnackbar(key: number, action: string): Promise<void> {
        const indexToRemove = this.snackbars.findIndex(
            (item) => item.key === key
        );
        if (indexToRemove >= 0) {
            const definition = this.snackbars[indexToRemove].definition;
            this.snackbars.splice(indexToRemove, 1);
            if (definition.onClose !== undefined) {
                definition.onClose(action);
            }
        }
    }
}

/**
 * Internal wrapper component for a snackbar definition
 * also contains a key for the snackbar and isOpen which
 * is necessary as binding to have aniated open and close
 */
interface SnackbarWrapper {
    /**
     * defines the added snackbar
     */
    definition: Notification;
    /**
     * if true, the snackbar is open
     * should be false initially and set to true with the next tick to enable open animation
     */
    isOpen: boolean;
    /**
     * the key for the snackbar, used internally to identify the snackbar
     */
    key: number;
}
</script>
<style scoped>
.progress-bar-wrapper {
    position: absolute;
    bottom: 0;
    left: 0;
    height: 5px;
    width: 100%;
    overflow: hidden;
    border-radius: 0 0 4px 4px;
}
.progress-bar {
    height: 100%;
    animation-name: progress-bar-animation;
    animation-timing-function: linear;
    background: white;
}

@keyframes progress-bar-animation {
    from {
        width: 0%;
    }
    to {
        width: 100%;
    }
}
</style>