<template>
    <div>
        <page-title :title="title">
            <slot name="append-title"/>
        </page-title>
        <br/>
        <div>
            <v-row class="d-flex">
                <v-col
                    class="shrink align-center"
                    v-for="(item, index) in currentItems"
                    :key="startIndex + index"
                    xl="3"
                    lg="4"
                    md="6"
                    sm="12"
                    cols="12"
                >
                    <slot :item="item"/>
                </v-col>
            </v-row>
            <v-row class="d-flex align-center justify-center mt-8">
                <v-pagination
                    v-model="internalPage"
                    :length="paginationLength"
                    :total-visible="6"
                ></v-pagination>
                <v-select
                    v-model="pageSize"
                    :items="pageSizes"
                    item-text="key"
                    item-value="value"
                    label="Items per Page"
                    style="flex: 0 1 100px"
                ></v-select>
            </v-row>
        </div>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop, Watch } from "vue-property-decorator";
import PageTitle from "./PageTitle.vue";

/**
 * Pagination control to paginate different items
 * Has a slot which can be used to display the item.
 */
@Component({
    name: "Pagination",
    components: {
        PageTitle
    }
})
export default class Pagination extends Vue {

    /**
     * Title of the Page
     */
    @Prop({default: "", type: String})
    title!: string

    /**
     * All items which are displayed
     */
    @Prop({ default: () => [] })
    private items!: any[];

    /**
     * Possible Page sizes
     */
    private readonly pageSizes: PageSize[] = [
        { key: "5", value: 5 },
        { key: "10", value: 10 },
        { key: "15", value: 15 },
        { key: "20", value: 20 },
        { key: "25", value: 25 },
        { key: "All", value: Number.MAX_SAFE_INTEGER },
    ];

    /**
     * The internal current page index, indexed from 1
     */
    private internalPage = 1;
    /**
     * The current page size
     */
    private pageSize = 5;

    /**
     * Getter for the page, indexed from 0
     */
    private get page(): number {
        return this.internalPage -1;
    }

    /**
     * Setter for the page, indexed from 0
     */
    private set page(value: number) {
        this.internalPage = value + 1;
    }

    /**
     * The current page count
     */
    private get paginationLength(): number {
        return Math.ceil(this.items.length / this.pageSize);
    }

    /**
     * The first index displayed
     */
    private get startIndex(): number {
        return this.page * this.pageSize;
    }

    /**
     * Gets the items on the current page
     */
    private get currentItems(): any[] {
        return this.items.slice(this.startIndex, this.startIndex + this.pageSize);
    }

    /**
     * If the amount of items per page is changed, the page size needs to be adapted.
     * Updates the page, so that the current first item will still be displayed
     */
    @Watch("pageSize")
    private handlePageSizeChanged(newSize: number, oldSize: number): void {
        const currentFirstItem = this.page * oldSize;
        this.page = Math.floor(currentFirstItem / newSize);
    }

    /**
     * Watches pagination length and ensures that the page is always in bounds
     */
    @Watch("paginationLength")
    private handlePaginationLengthChanged(): void {
        this.page = Math.max(0, Math.min(this.page, this.paginationLength - 1));
    }
}

/**
 * Defines a PageSize
 */
interface PageSize {
    key: string;
    value: number;
}
</script>
