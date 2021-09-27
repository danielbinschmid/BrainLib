<template>
    <div>
        <compute-plot-form
            @compute="addPlot"
            :isInSidebar="false"
        />

        <br />

        <v-container fluid>
            <pagination
                title="Plots"
                :items="currentPlots"
                :orderings="plotOrderings"
                :stringify="stringifyPlot"
                :pageSize.sync="plotsPageSize"
            >
                <template v-slot:default="{ item }">
                    <plot-card
                        :plot="item"
                        @selectPlot="activePlot = item"
                        @update:minimized="item.minimized = $event"
                        @deletePlot="deletePlot"
                    />
                </template>
            </pagination>
        </v-container>

        <plot-edit-view
            :activePlot="activePlot"
            @closePlot="activePlot = null"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import { Plot } from "../../data/Plot";
import * as api from "../../data/api";
import { getPlots, deletePlot, addPlot } from "../../api";
import ComputePlotForm from "./ComputePlotForm.vue";
import PlotCard from "./PlotCard.vue";
import PlotEditView from "./PlotEditView.vue";
import Pagination from "../Pagination.vue";

/**
 * Main component of the plots' layout for the Web UI.
 */
@Component({
    name: "PlotsLayout",
    components: {
        ComputePlotForm,
        PlotCard,
        PlotEditView,
        Pagination,
    },
})
export default class PlotsLayout extends Vue {
    /**
     * All plots
     */
    private plots: Plot[] = [];

    /**
     * Non-deleted plots
     */
    private get currentPlots(): Plot[] {
        const plotsToDelete = this.$store.state.plotsToDelete as Record<string, any>;
        return this.plots.filter(plot => !plotsToDelete[plot.id]);
    }

    /**
     * Currently selected plot
     */
    private activePlot: Plot | null = null;

    private readonly plotOrderings = [
        {
            name: "Last updated",
            order: (items: Plot[]) => items,
        },
        {
            name: "Id",
            order: (items: Plot[]) =>
                items.sort((a, b) => a.name.localeCompare(b.name)),
        },
    ];

    /**
     * Adds a new plot to the data.
     *
     * @param plot id, executionID, type and data of plot to create
     */
    private async addPlot(plot: api.PlotInput): Promise<void> {
        await addPlot(plot);
        await this.loadPlots();
    }

    /**
     * Deletes the specified plot.
     */
    private async deletePlot(plot: Plot): Promise<void> {
        this.$store.commit("addPlotToDelete", plot.id);
        const store = this.$store;

        this.$notifications.showNotification({
            icon: "mdi-delete",
            color: "warning",
            text: `Deleted plot ${plot.name}`,
            timeout: 10000,
            buttons: [{
                icon: "mdi-undo",
                text: "Undo",
                key: "undo"
            }],
            async onClose(action: string): Promise<void> {
                if (action == "undo") {
                    store.commit("removePlotToDelete", plot.id);
                } else {
                    await deletePlot(plot.id);
                }
            }
        })
    }

    /**
     * Load all plots into the Web-UI.
     */
    private async loadPlots(): Promise<void> {
        this.plots = ((await getPlots()) ?? []).map((plot) => ({
            ...plot,
            minimized: false,
        }));
    }

    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        this.loadPlots();
    }

    /**
     * Stringifies a plot
     */
    private stringifyPlot(plot: Plot): string {
        return plot.name + ": " + plot.type;
    }

    /**
     * Getter for the page size
     */
    private get plotsPageSize(): number {
        return this.$store.state.persist.plotsPageSize;
    }

    /**
     * Setter for the page size
     */
    private set plotsPageSize(value: number) {
        this.$store.commit("setPlotsPageSize", value);
    }
}
</script>
