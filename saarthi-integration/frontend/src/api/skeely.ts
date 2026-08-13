/**
 * V1 backend does not currently expose a dedicated SKEELY HTTP router.
 * SKEELY/body-language aggregates are available through GET /dashboard.
 */
import { dashboardApi } from './dashboard';
export const skeelyApi = { get: async () => (await dashboardApi.get()).skelly };
