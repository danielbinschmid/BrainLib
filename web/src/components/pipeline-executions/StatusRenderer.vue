<template>
    <div>
        <v-tooltip top>
            <template v-slot:activator="{ on, attrs }">
                <div class="text-center">
                    <span class="card-title-flex-box" v-bind="attrs" v-on="on">
                        <v-icon
                            v-if="status != 'Running'"
                            x-large
                            :color="statusIconColor"
                        >
                            {{ statusIcon }}
                        </v-icon>
                        <v-progress-circular
                            v-if="status == 'Running'"
                            indeterminate
                            color="primary"
                            :size="35"
                        >
                        </v-progress-circular>
                    </span>
                </div>
            </template>
            <span>{{ status }}</span>
        </v-tooltip>
    </div>
</template>
<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import { PipelineStatus } from "../../data/PipelineStatus";

@Component({
    name: "StatusRenderer",
})
export default class StatusRenderer extends Vue {
    /**
     * The status of the pipeline.
     */
    @Prop()
    status!:
        | "Initializing"
        | "Pending"
        | "Running"
        | "Paused"
        | "Failed"
        | "Success";

    /**
     * Getter for the status icon.
     *
     * @returns the icon of the status
     */
    private get statusIcon(): string {
        if (this.status == PipelineStatus.INITIALIZING) {
            return "mdi-cached";
        } else if (this.status == PipelineStatus.PENDING) {
            return "mdi-history";
        } else if (this.status == PipelineStatus.PAUSED) {
            return "mdi-pause-circle";
        } else if (this.status == PipelineStatus.FAILED) {
            return "mdi-close-circle";
        } else if (this.status == PipelineStatus.SUCCESS) {
            return "mdi-checkbox-marked-circle";
        } else {
            return "";
        }
    }

    /**
     * Getter for the status icon color.
     *
     * @returns the color of the icon
     */
    private get statusIconColor(): string {
        if (this.status == PipelineStatus.FAILED) {
            return "red";
        } else if (this.status == PipelineStatus.SUCCESS) {
            return "green";
        } else {
            return "primary";
        }
    }
}
</script>

<style>
.card-title-flex-box {
    flex: 1 0 0px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
</style>